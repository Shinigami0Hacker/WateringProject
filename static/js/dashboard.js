// Dashboard JavaScript for Smart Farm Control System

class DashboardManager {
    constructor() {
        this.dashboardData = null;
        this.heatmapData = null;
        this.updateInterval = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadDashboardData();
        this.startAutoUpdate();
    }

    bindEvents() {
        // Bind to control button changes to update dashboard
        document.addEventListener('wateringStatusChanged', (e) => {
            this.updateWateringStatus(e.detail);
        });

        document.addEventListener('pumpingStatusChanged', (e) => {
            this.updatePumpingStatus(e.detail);
        });
    }

    async loadDashboardData() {
        try {
            const response = await window.authManager.makeAuthenticatedRequest('/api/dashboard');
            
            if (!response) return; // Auth manager handled redirect
            
            this.dashboardData = await response.json();
            this.updateDashboard();
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
            // Use sample data as fallback
            this.loadSampleData();
        }
    }

    async loadHeatmapData() {
        try {
            const response = await window.authManager.makeAuthenticatedRequest('/api/dashboard/heatmap');
            
            if (!response) return; // Auth manager handled redirect
            
            this.heatmapData = await response.json();
            this.renderHeatmap();
        } catch (error) {
            console.error('Failed to load heatmap data:', error);
            // Use sample data as fallback
            this.loadSampleHeatmapData();
        }
    }

    loadSampleData() {
        // Fallback to sample data if API fails
        this.dashboardData = {
            pumping_status: {
                active: false,
                status: "Inactive",
                last_updated: new Date().toISOString()
            },
            watering_status: {
                active: false,
                status: "Inactive",
                last_updated: new Date().toISOString()
            },
            float_sensor: {
                status: true,
                reading: "Water Detected",
                last_updated: new Date().toISOString()
            },
            schedule_status: {
                has_schedule: true,
                watering_time: "08:00",
                excluded_dates: ["2025-10-25", "2025-10-26"],
                last_updated: new Date().toISOString()
            },
            water_level: {
                current_level: 3,
                max_level: 5,
                percentage: 60,
                status: "Normal",
                last_updated: new Date().toISOString()
            }
        };
        this.updateDashboard();
    }

    loadSampleHeatmapData() {
        // Generate sample heatmap data
        this.heatmapData = this.generateSampleHeatmapData();
        this.renderHeatmap();
    }

    generateSampleHeatmapData() {
        const data = [];
        // Sample {date: string, watering_count: number, color_intensity: number, color: string, tooltip: string}
        let watering_dates = [];
        const today = new Date();
        for (let i = 29; i >= 0; i--) {
            const date = new Date(today);
            date.setDate(date.getDate() - i);
            const wateringCount = Math.floor(Math.random() * level);
            
            let color, intensity;
            if (wateringCount === 0) {
                color = "#ebedf0";
                intensity = 0;
            } else if (wateringCount === 1) {
                color = "#c6e48b";
                intensity = 1;
            } else if (wateringCount === 2) {
                color = "#7bc96f";
                intensity = 2;
            }

            data.push({
                date: date.toISOString().split('T')[0],
                watering_count: wateringCount,
                color_intensity: intensity,
                color: color,
                tooltip: `${date.toLocaleDateString()}: ${wateringCount} watering${wateringCount !== 1 ? 's' : ''}`
            });
        }
        
        return data;
    }

    updateDashboard() {
        if (!this.dashboardData) return;
        this.updateStatusCards();
        this.updateWaterLevel();
    }

    updateStatusCards() {
        // Update pumping status
        const pumpingCard = document.querySelector('.pumping-status');
        const pumpingStatus = document.getElementById('pumpingStatus');
        const pumpingTime = document.getElementById('pumpingTime');
        
        if (this.dashboardData.pumping_status.active) {
            pumpingCard.classList.remove('inactive');
            pumpingCard.classList.add('active');
            pumpingStatus.textContent = 'Active';
        } else {
            pumpingCard.classList.remove('active');
            pumpingCard.classList.add('inactive');
            pumpingStatus.textContent = 'Inactive';
        }
        pumpingTime.textContent = this.formatTime(this.dashboardData.pumping_status.last_updated);

        // Update watering status
        const wateringCard = document.querySelector('.watering-status');
        const wateringStatus = document.getElementById('wateringStatus');
        const wateringTime = document.getElementById('wateringTime');
        
        if (this.dashboardData.watering_status.active) {
            wateringCard.classList.remove('inactive');
            wateringCard.classList.add('active');
            wateringStatus.textContent = 'Active';
        } else {
            wateringCard.classList.remove('active');
            wateringCard.classList.add('inactive');
            wateringStatus.textContent = 'Inactive';
        }
        wateringTime.textContent = this.formatTime(this.dashboardData.watering_status.last_updated);

        const sensorCard = document.querySelector('.sensor-status');
        const sensorStatus = document.getElementById('sensorStatus');
        const sensorTime = document.getElementById('sensorTime');
        
        if (this.dashboardData.float_sensor.status) {
            sensorCard.classList.remove('inactive');
            sensorCard.classList.add('active');
            sensorStatus.textContent = 'Water Detected';
        } else {
            sensorCard.classList.remove('active');
            sensorCard.classList.add('inactive');
            sensorStatus.textContent = 'No Water';
        }
        sensorTime.textContent = this.formatTime(this.dashboardData.float_sensor.last_updated);

        const scheduleCard = document.querySelector('.schedule-status');
        const scheduleStatus = document.getElementById('scheduleStatus');
        const scheduleTime = document.getElementById('scheduleTime');
        
        if (this.dashboardData.schedule_status && this.dashboardData.schedule_status.has_schedule) {
            scheduleCard.classList.remove('inactive');
            scheduleCard.classList.add('active');
            scheduleStatus.textContent = 'Scheduled';
        } else {
            scheduleCard.classList.remove('active');
            scheduleCard.classList.add('inactive');
            scheduleStatus.textContent = 'No Schedule';
        }
        scheduleTime.textContent = this.formatTime(this.dashboardData.schedule_status ? this.dashboardData.schedule_status.last_updated : new Date().toISOString());
    }

    updateWaterLevel() {
        const waterLevel = this.dashboardData.water_level;
        
        // Update water fill height
        const waterFill = document.getElementById('waterFill');
        waterFill.style.height = `${waterLevel.percentage}%`;
        
        // Update water level text
        document.getElementById('waterLevelText').textContent = `${waterLevel.current_level}/${waterLevel.max_level}`;
        document.getElementById('currentLevel').textContent = waterLevel.current_level;
        document.getElementById('levelPercentage').textContent = `${waterLevel.percentage}%`;
        
        // Update status with color coding
        const levelStatus = document.getElementById('levelStatus');
        levelStatus.textContent = waterLevel.status;
        levelStatus.className = `level-status ${waterLevel.status.toLowerCase()}`;
    }

    renderHeatmap() {
        if (!this.heatmapData) return;

        const heatmapGrid = document.getElementById('heatmapGrid');
        heatmapGrid.innerHTML = '';

        this.heatmapData.forEach(day => {
            const cell = document.createElement('div');
            cell.className = 'heatmap-cell';
            cell.style.backgroundColor = day.color;
            cell.setAttribute('data-tooltip', day.tooltip);
            heatmapGrid.appendChild(cell);
        });
    }


    updateWateringStatus(isActive) {
        if (this.dashboardData) {
            this.dashboardData.watering_status.active = isActive;
            this.dashboardData.watering_status.status = isActive ? "Active" : "Inactive";
            this.dashboardData.watering_status.last_updated = new Date().toISOString();
            
            if (isActive && this.dashboardData.water_level.current_level > 1) {
                this.dashboardData.water_level.current_level -= 1;
                this.dashboardData.water_level.percentage = (this.dashboardData.water_level.current_level / this.dashboardData.water_level.max_level) * 100;
                this.dashboardData.water_level.status = this.getWaterLevelStatus(this.dashboardData.water_level.current_level);
            } else if (!isActive && this.dashboardData.water_level.current_level < 5) {
                this.dashboardData.water_level.current_level += 1;
                this.dashboardData.water_level.percentage = (this.dashboardData.water_level.current_level / this.dashboardData.water_level.max_level) * 100;
                this.dashboardData.water_level.status = this.getWaterLevelStatus(this.dashboardData.water_level.current_level);
            }
            this.updateDashboard();
        }
    }

    updatePumpingStatus(isActive) {
        if (this.dashboardData) {
            this.dashboardData.pumping_status.active = isActive;
            this.dashboardData.pumping_status.status = isActive ? "Active" : "Inactive";
            this.dashboardData.pumping_status.last_updated = new Date().toISOString();
            
            if (isActive && this.dashboardData.water_level.current_level < 5) {
                this.dashboardData.water_level.current_level += 1;
                this.dashboardData.water_level.percentage = (this.dashboardData.water_level.current_level / this.dashboardData.water_level.max_level) * 100;
                this.dashboardData.water_level.status = this.getWaterLevelStatus(this.dashboardData.water_level.current_level);
            } else if (!isActive && this.dashboardData.water_level.current_level > 1) {
                this.dashboardData.water_level.current_level -= 1;
                this.dashboardData.water_level.percentage = (this.dashboardData.water_level.current_level / this.dashboardData.water_level.max_level) * 100;
                this.dashboardData.water_level.status = this.getWaterLevelStatus(this.dashboardData.water_level.current_level);
            }
            
            this.updateDashboard();
        }
    }

    updateScheduleStatus(hasSchedule, wateringTime = null, excludedDates = []) {
        if (this.dashboardData) {
            this.dashboardData.schedule_status = {
                has_schedule: hasSchedule,
                watering_time: wateringTime,
                excluded_dates: excludedDates,
                last_updated: new Date().toISOString()
            };
            this.updateDashboard();
        }
    }
    getWaterLevelStatus(level) {
        if (level >= 4) return "High";
        if (level >= 2) return "Normal";
        return "Low";
    }
    formatTime(isoString) {
        const date = new Date(isoString);
        return date.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit',
            hour12: false 
        });
    }
    startAutoUpdate() {
        this.updateInterval = setInterval(() => {
            this.loadDashboardData();
            this.loadHeatmapData();
        }, 30000);
    }
    stopAutoUpdate() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
            this.updateInterval = null;
        }
    }
    refresh() {
        this.loadDashboardData();
        this.loadHeatmapData();
    }
}
document.addEventListener('DOMContentLoaded', () => {
    window.dashboardManager = new DashboardManager();
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = DashboardManager;
}
