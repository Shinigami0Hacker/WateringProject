# Smart Farm Control System

A modern web-based control system for smart farming operations, built with FastAPI, featuring watering and pumping controls with scheduling capabilities.

## Features

- **Authentication**: Secure login with JWT tokens and 2-day cookie expiration
- **System Dashboard**: Real-time status indicators and visualizations
  - Pumping and watering status indicators
  - Float sensor status monitoring
  - Water level visualization with industrial HMI-style tank display
  - Watering activity heatmap (GitHub-style contribution graph)
- **Manual Controls**: Start/stop watering and pumping systems
- **Scheduling**: Set daily watering times with date exclusions
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Updates**: Live status updates and notifications
- **Sample Data**: Comprehensive test data generator for development
- **MQTT Integration**: Ready for IoT device communication
- **Docker Support**: Complete containerized setup with Nginx and MQTT

## Project Structure

```
smart-farm/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Multi-service setup
├── templates/
│   └── index.html         # Main web interface
├── static/
│   ├── css/
│   │   └── style.css      # Responsive styles
│   ├── js/
│   │   └── app.js         # Frontend JavaScript
│   └── images/            # Static images
├── nginx/
│   ├── nginx.conf         # Nginx configuration
│   └── conf.d/
│       └── smart-farm.conf # Site-specific config
├── mqtt/
│   ├── mosquitto.conf     # MQTT broker config
│   ├── passwd             # MQTT authentication
│   ├── data/              # MQTT persistence
│   └── log/               # MQTT logs
└── README.md
```

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone and navigate to the project**:
   ```bash
   cd smart-farm
   ```

2. **Start all services**:
   ```bash
   docker-compose up -d
   ```

3. **Access the application**:
   - Web Interface: http://localhost
   - API Documentation: http://localhost/docs
   - MQTT Broker: localhost:1883

### Manual Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the application**:
   - Web Interface: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Services

### FastAPI Application (Port 8000)
- Main web application
- REST API endpoints
- Static file serving

### Nginx (Port 80/443)
- Reverse proxy
- Static file optimization
- SSL termination (when configured)

### MQTT Broker (Port 1883/9001)
- Eclipse Mosquitto
- WebSocket support on port 9001
- Authentication enabled

### Redis (Port 6379)
- Caching and session storage
- Message queuing support

## API Endpoints

### Authentication Endpoints
- `GET /login` - Login page
- `POST /api/login` - Authenticate user
- `POST /api/logout` - Logout user
- `GET /api/me` - Get current user info

### Control Endpoints (Requires Authentication)
- `POST /api/watering` - Control watering system
- `POST /api/pumping` - Control pumping system

### Schedule Endpoints (Requires Authentication)
- `GET /api/schedule` - Get current schedule
- `POST /api/schedule` - Set watering schedule
- `DELETE /api/schedule` - Delete schedule

### Dashboard Endpoints (Requires Authentication)
- `GET /api/dashboard` - Get system status and water level data
- `GET /api/dashboard/heatmap` - Get watering activity heatmap data
- `GET /api/dashboard/historical` - Get historical data for charts

## Usage

### Authentication
1. **Default Credentials**:
   - Username: `vanthao@210568`
   - Password: `Th@o1thinh`
2. Login once and stay authenticated for 2 days
3. Use the logout button to end your session

### Dashboard
1. **System Status**: View real-time status of pumping, watering, and float sensor
2. **Water Level**: Monitor current water level with visual tank representation
3. **Activity Heatmap**: Track watering activity over the last 30 days
4. **Auto-Update**: Dashboard refreshes every 30 seconds automatically

### Manual Controls
1. Click "Start Watering" to begin watering
2. Click "Start Pumping" to begin pumping
3. Buttons will toggle between start/stop states

### Scheduling
1. Set a daily watering time using the time picker
2. Add dates to exclude from watering schedule
3. Click "Save Schedule" to activate
4. Use "Delete Schedule" to remove current schedule

## Responsive Design

- **Desktop**: Two-column layout with side-by-side sections
- **Mobile**: Single-column layout that stretches full width
- **Tablet**: Adaptive layout based on screen size

## MQTT Integration

The system is ready for MQTT integration with topics:
- `smartfarm/watering/control` - Watering control commands
- `smartfarm/pumping/control` - Pumping control commands
- `smartfarm/schedule/update` - Schedule updates
- `smartfarm/status/watering` - Watering status updates
- `smartfarm/status/pumping` - Pumping status updates

## Development

### Adding New Features
1. Update `main.py` for new API endpoints
2. Modify `templates/index.html` for UI changes
3. Update `static/css/style.css` for styling
4. Enhance `static/js/app.js` for frontend logic

### Environment Variables
Copy `env.example` to `.env` and configure:
- MQTT broker settings
- Redis configuration
- Application secrets

## Security

- **JWT Authentication**: Secure token-based authentication
- **Cookie Security**: HttpOnly cookies with 2-day expiration
- **Password Protection**: All API endpoints require authentication
- **MQTT Authentication**: Enabled with username/password
- **Nginx Security Headers**: XSS protection, content type validation
- **Input Validation**: All endpoints validate input data
- **CORS Protection**: Configured for secure cross-origin requests

## Monitoring

- Health check endpoints available
- Structured logging
- Docker health checks
- Nginx access logs

## Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure ports 80, 1883, 6379, and 8000 are available
2. **Permission issues**: Check Docker volume permissions
3. **MQTT connection**: Verify broker is running and credentials are correct

### Logs
```bash
# View application logs
docker-compose logs app

# View MQTT logs
docker-compose logs mqtt

# View Nginx logs
docker-compose logs nginx
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the repository.
