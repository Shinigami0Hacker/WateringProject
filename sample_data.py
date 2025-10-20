"""
Sample data generator for Smart Farm Dashboard testing
"""
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any

class SampleDataGenerator:
    def __init__(self):
        self.current_water_level = 3  # Current level (1-5)
        self.pumping_active = False
        self.watering_active = False
        self.float_sensor_status = True  # True = water detected, False = no water
        
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get current dashboard status data"""
        return {
            "pumping_status": {
                "active": self.pumping_active,
                "status": "Active" if self.pumping_active else "Inactive",
                "last_updated": datetime.now().isoformat()
            },
            "watering_status": {
                "active": self.watering_active,
                "status": "Active" if self.watering_active else "Inactive",
                "last_updated": datetime.now().isoformat()
            },
            "float_sensor": {
                "status": self.float_sensor_status,
                "reading": "Water Detected" if self.float_sensor_status else "No Water",
                "last_updated": datetime.now().isoformat()
            },
            "schedule_status": {
                "has_schedule": True,  # You can change this to False to test "No Schedule"
                "watering_time": "08:00",
                "excluded_dates": ["2025-10-25", "2025-10-26"],
                "last_updated": datetime.now().isoformat()
            },
            "water_level": {
                "current_level": self.current_water_level,
                "max_level": 5,
                "percentage": (self.current_water_level / 5) * 100,
                "status": self._get_water_level_status(),
                "last_updated": datetime.now().isoformat()
            }
        }
    
    def _get_water_level_status(self) -> str:
        """Get water level status description"""
        if self.current_water_level >= 4:
            return "High"
        elif self.current_water_level >= 2:
            return "Normal"
        else:
            return "Low"
    
    def generate_watering_heatmap_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """Generate watering activity heatmap data for the last N days"""
        heatmap_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            date = base_date + timedelta(days=i)
            
            # Generate random watering activity (0-3 times per day)
            watering_count = random.choices([0, 1, 2, 3], weights=[40, 35, 20, 5])[0]
            
            # Determine color intensity based on watering count
            if watering_count == 0:
                color_intensity = 0
                color = "#ebedf0"  # No activity
            elif watering_count == 1:
                color_intensity = 1
                color = "#c6e48b"  # Light green
            elif watering_count == 2:
                color_intensity = 2
                color = "#7bc96f"  # Medium green
            else:  # 3 or more
                color_intensity = 3
                color = "#239a3b"  # Dark green
            
            heatmap_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "watering_count": watering_count,
                "color_intensity": color_intensity,
                "color": color,
                "tooltip": f"{date.strftime('%B %d, %Y')}: {watering_count} watering{'s' if watering_count != 1 else ''}"
            })
        
        return heatmap_data
    
    def simulate_pumping_toggle(self):
        """Simulate pumping toggle"""
        self.pumping_active = not self.pumping_active
        if self.pumping_active:
            # When pumping starts, water level might increase
            if self.current_water_level < 5:
                self.current_water_level += 1
        else:
            # When pumping stops, water level might decrease slightly
            if self.current_water_level > 1:
                self.current_water_level -= 1
    
    def simulate_watering_toggle(self):
        """Simulate watering toggle"""
        self.watering_active = not self.watering_active
        if self.watering_active:
            # When watering starts, water level decreases
            if self.current_water_level > 1:
                self.current_water_level -= 1
        else:
            # When watering stops, water level might increase slightly
            if self.current_water_level < 5:
                self.current_water_level += 1
    
    def simulate_float_sensor_change(self):
        """Simulate float sensor status change"""
        self.float_sensor_status = not self.float_sensor_status
        # Update water level based on sensor
        if not self.float_sensor_status:  # No water detected
            self.current_water_level = 1
        else:  # Water detected
            self.current_water_level = max(2, self.current_water_level)
    
    def get_historical_data(self, days: int = 7) -> Dict[str, Any]:
        """Get historical data for charts and trends"""
        historical_data = {
            "water_level_history": [],
            "pumping_activity": [],
            "watering_activity": []
        }
        
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days * 24):  # Hourly data
            timestamp = base_date + timedelta(hours=i)
            
            # Simulate water level changes
            level_change = random.uniform(-0.1, 0.1)
            self.current_water_level = max(1, min(5, self.current_water_level + level_change))
            
            historical_data["water_level_history"].append({
                "timestamp": timestamp.isoformat(),
                "level": round(self.current_water_level, 1),
                "percentage": round((self.current_water_level / 5) * 100, 1)
            })
            
            # Simulate pumping activity
            pumping_active = random.choice([True, False])
            historical_data["pumping_activity"].append({
                "timestamp": timestamp.isoformat(),
                "active": pumping_active
            })
            
            # Simulate watering activity
            watering_active = random.choice([True, False])
            historical_data["watering_activity"].append({
                "timestamp": timestamp.isoformat(),
                "active": watering_active
            })
        
        return historical_data

# Global instance for testing
sample_data = SampleDataGenerator()

# Test data for immediate use
def get_test_dashboard_data():
    """Get test dashboard data"""
    return sample_data.get_dashboard_data()

def get_test_heatmap_data():
    """Get test heatmap data"""
    return sample_data.generate_watering_heatmap_data(30)

def get_test_historical_data():
    """Get test historical data"""
    return sample_data.get_historical_data(7)

# Sample data for testing
if __name__ == "__main__":
    print("Sample Dashboard Data:")
    print(sample_data.get_dashboard_data())
    print("\nSample Heatmap Data (first 5 days):")
    heatmap = sample_data.generate_watering_heatmap_data(30)
    for day in heatmap[:5]:
        print(f"{day['date']}: {day['watering_count']} waterings, color: {day['color']}")
