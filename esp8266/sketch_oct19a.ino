// ESP8266 Smart Farm Controller (WiFi + MQTT)
// Pins mapping per design.txt
// D1 -> relay watering (output)
// D2 -> relay pumping  (output)
// D3 -> ultrasonic trig (output)
// D4 -> ultrasonic echo (input)
// D5 -> rain sensor     (input)
// D6 -> float sensor    (input)
// D7 -> siren           (output)
// D8 -> overflow actor  (output)

#include <ESP8266WiFi.h>
#include <ESP8266WiFiMulti.h>
#include <ESP8266mDNS.h>
#include <WiFiClient.h>
#include <PubSubClient.h>

// -------------------- Configuration --------------------
// WiFi
const char* ssid = "LamThao1";
const char* password = "Thao1Thinh";

// TCP control server
const uint16_t TCP_PORT = 8000; // Receive start/stop commands

// MQTT
const char* mqttServer = "10.10.1.2";
const uint16_t mqttPort = 1883;
const char* mqttTopicStatus = "status/watering"; // Sends "true-false-..." every 1s

// Safety timings
const unsigned long MAX_RUN_MS = 30UL * 60UL * 1000UL;       // 30 minutes force stop
const unsigned long OVERFLOW_LOCKOUT_MS = 30UL * 1000UL;     // 30s lockout after overflow
const unsigned long ULTRASONIC_WATERING_PAUSE_MS = 10UL * 1000UL; // 10s watering pause
// When ultrasonic triggers, we will pump until overflow triggers (no fixed timeout)

// Ultrasonic threshold (cm)
const int ULTRASONIC_THRESHOLD_CM = 10;

// -------------------- Pins --------------------
const int PIN_WATERING_RELAY = D1;
const int PIN_PUMPING_RELAY  = D2;
const int PIN_US_TRIG        = D3;
const int PIN_US_ECHO        = D4;
const int PIN_RAIN_SENSOR    = D5; // assume digital HIGH=wet
const int PIN_FLOAT_SENSOR   = D6; // assume digital HIGH=water present
const int PIN_SIREN          = D7;
const int PIN_OVERFLOW_ACTOR = D8; // drive overflow actuator when needed

// -------------------- Networking --------------------
WiFiServer server(TCP_PORT);
WiFiClient espClient;
PubSubClient mqtt(espClient);

// -------------------- State --------------------
String MAC;
String IP;

bool wateringActive = false;
bool pumpingActive  = false;

unsigned long wateringStartMs = 0;
unsigned long pumpingStartMs  = 0;
unsigned long lastStatusPublishMs = 0;

// Overflow lockout for pumping
bool pumpingLockout = false;
unsigned long pumpingLockoutUntil = 0;

// Ultrasonic-triggered sequence state
enum class UsSequenceStep { Idle, PauseWatering, Pumping };
UsSequenceStep usStep = UsSequenceStep::Idle;
unsigned long usStepUntil = 0;

// -------------------- Helpers --------------------
long readUltrasonicCm() {
  // Trigger pulse
  digitalWrite(PIN_US_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_US_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_US_TRIG, LOW);
  // Read echo
  long duration = pulseIn(PIN_US_ECHO, HIGH, 30000UL); // timeout 30ms
  if (duration == 0) return -1; // no reading
  long cm = duration / 58; // convert to cm
  return cm;
}

bool isFloatTriggered() {
  // True when float sensor indicates stop watering
  int v = digitalRead(PIN_FLOAT_SENSOR);
  return v == HIGH; // adjust if wiring inverts logic
}

bool isOverflowTriggered() {
  // For overflow we reuse ultrasonic as proxy or connect a dedicated sensor on D8 as input.
  // Here we assume D8 is an output actor; overflow trigger derived from ultrasonic too high.
  long cm = readUltrasonicCm();
  return (cm > 0 && cm < ULTRASONIC_THRESHOLD_CM); // small distance -> overflow near top
}

bool isRaining() {
  int v = digitalRead(PIN_RAIN_SENSOR);
  return v == HIGH; // adjust as needed
}

void ensureMqttConnected() {
  if (mqtt.connected()) return;
  String clientId = String("esp8266-") + MAC;
  while (!mqtt.connected()) {
    if (mqtt.connect(clientId.c_str())) {
      break;
    }
    delay(500);
  }
}

void publishStatus() {
  // Compose status string in order: D1..D8 as true/false
  // D1 watering relay, D2 pumping relay, D3 us trig (out), D4 us echo (in),
  // D5 rain, D6 float, D7 siren, D8 overflow actor
  String status = String(wateringActive ? "true" : "false");
  status += "-";
  status += (pumpingActive ? "true" : "false");
  status += "-";
  status += (digitalRead(PIN_US_TRIG) == HIGH ? "true" : "false");
  status += "-";
  status += (digitalRead(PIN_US_ECHO) == HIGH ? "true" : "false");
  status += "-";
  status += (isRaining() ? "true" : "false");
  status += "-";
  status += (isFloatTriggered() ? "true" : "false");
  status += "-";
  status += (digitalRead(PIN_SIREN) == HIGH ? "true" : "false");
  status += "-";
  status += (digitalRead(PIN_OVERFLOW_ACTOR) == HIGH ? "true" : "false");

  mqtt.publish(mqttTopicStatus, status.c_str());
}

void start_watering() {
  if (wateringActive) return;
  digitalWrite(PIN_WATERING_RELAY, HIGH);
  wateringActive = true;
  wateringStartMs = millis();
}

void stop_watering() {
  if (!wateringActive) return;
  digitalWrite(PIN_WATERING_RELAY, LOW);
  wateringActive = false;
}

void start_pumping() {
  if (pumpingActive) return;
  if (pumpingLockout && millis() < pumpingLockoutUntil) return; // still in lockout
  digitalWrite(PIN_PUMPING_RELAY, HIGH);
  pumpingActive = true;
  pumpingStartMs = millis();
}

void stop_pumping() {
  if (!pumpingActive) return;
  digitalWrite(PIN_PUMPING_RELAY, LOW);
  pumpingActive = false;
}

void triggerOverflowAlarm(bool on) {
  digitalWrite(PIN_SIREN, on ? HIGH : LOW);
  digitalWrite(PIN_OVERFLOW_ACTOR, on ? HIGH : LOW);
}

void handleSafety() {
  unsigned long now = millis();

  // Float sensor -> Stop watering immediately
  if (wateringActive && isFloatTriggered()) {
    stop_watering();
  }

  // Overflow -> Stop pumping, lockout 30s
  if (pumpingActive && isOverflowTriggered()) {
    stop_pumping();
    pumpingLockout = true;
    pumpingLockoutUntil = now + OVERFLOW_LOCKOUT_MS;
    triggerOverflowAlarm(true);
  }
  if (pumpingLockout && now >= pumpingLockoutUntil) {
    pumpingLockout = false;
    triggerOverflowAlarm(false);
  }

  // Force-stop after 30 minutes
  if (wateringActive && (now - wateringStartMs >= MAX_RUN_MS)) {
    stop_watering();
  }
  if (pumpingActive && (now - pumpingStartMs >= handleSafety)) {
    stop_pumping();
  }
}

void handleUltrasonicSequence() {
  unsigned long now = millis();

  // Check trigger while watering
  if (usStep == UsSequenceStep::Idle && wateringActive) {
    long cm = readUltrasonicCm();
    if (cm > ULTRASONIC_THRESHOLD_CM) {
      // Stop watering for 10s, then pump 10s, then resume watering
      stop_watering();
      usStep = UsSequenceStep::PauseWatering;
      usStepUntil = now + ULTRASONIC_WATERING_PAUSE_MS;
    }
  }

  if (usStep == UsSequenceStep::PauseWatering && now >= usStepUntil) {
    // After 10s pause, start pumping and keep pumping until overflow triggers
    start_pumping();
    usStep = UsSequenceStep::Pumping;
  } else if (usStep == UsSequenceStep::Pumping) {
    // Keep pumping until overflow condition (or safety already stopped pumping)
    if (isOverflowTriggered() || !pumpingActive) {
      stop_pumping();
      start_watering();
      usStep = UsSequenceStep::Idle;
    }
  }
}

void handleTcpServer() {
  WiFiClient client = server.available();
  if (!client) return;

  // Wait for data
  unsigned long start = millis();
  while (!client.available() && millis() - start < 1000) {
    delay(1);
  }
  if (!client.available()) {
    client.stop();
    return;
  }

  String req = client.readStringUntil('\n');
  // Minimal parser: GET /path HTTP/1.1
  if (req.startsWith("GET ")) {
    int sp = req.indexOf(' ', 4);
    String path = req.substring(4, sp);

    if (path == "/watering/start") {
      start_watering();
    } else if (path == "/watering/stop") {
      stop_watering();
    } else if (path == "/pumping/start") {
      start_pumping();
    } else if (path == "/pumping/stop") {
      stop_pumping();
    }
  }

  // Per requirement: return code 200, without body nor header
  client.print("HTTP/1.1 200 OK\r\n\r\n");
  client.stop();
}

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_WATERING_RELAY, OUTPUT);
  pinMode(PIN_PUMPING_RELAY, OUTPUT);
  pinMode(PIN_US_TRIG, OUTPUT);
  pinMode(PIN_US_ECHO, INPUT);
  pinMode(PIN_RAIN_SENSOR, INPUT);
  pinMode(PIN_FLOAT_SENSOR, INPUT);
  pinMode(PIN_SIREN, OUTPUT);
  pinMode(PIN_OVERFLOW_ACTOR, OUTPUT);

  digitalWrite(PIN_WATERING_RELAY, LOW);
  digitalWrite(PIN_PUMPING_RELAY, LOW);
  digitalWrite(PIN_US_TRIG, LOW);
  digitalWrite(PIN_SIREN, LOW);
  digitalWrite(PIN_OVERFLOW_ACTOR, LOW);

  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.println();
  Serial.println("Connecting to Wi-Fi...");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print('.');
  }
  MAC = WiFi.macAddress();
  IP = WiFi.localIP().toString();
  Serial.println();
  Serial.print("Connected. IP: "); Serial.println(IP);
  Serial.print("MAC: "); Serial.println(MAC);

  server.begin();

  mqtt.setServer(mqttServer, mqttPort);
  ensureMqttConnected();
}

void loop() {
  // Keep MQTT alive
  ensureMqttConnected();
  mqtt.loop();

  // Handle incoming TCP requests
  handleTcpServer();

  // Safety checks
  handleSafety();

  // Ultrasonic sequence management
  handleUltrasonicSequence();

  // Publish status every 1s
  unsigned long now = millis();
  if (now - lastStatusPublishMs >= 1000) {
    publishStatus();
    lastStatusPublishMs = now;
  }
}
