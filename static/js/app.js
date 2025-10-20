// Smart Farm Control System JavaScript

class SmartFarmController {
    constructor() {
        this.wateringActive = false;
        this.pumpingActive = false;
        this.excludedDates = [];
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadSchedule();
    }

    bindEvents() {
        // Control buttons
        document.getElementById('wateringBtn').addEventListener('click', () => this.toggleWatering());
        document.getElementById('pumpingBtn').addEventListener('click', () => this.togglePumping());
        
        // Schedule controls
        document.getElementById('saveSchedule').addEventListener('click', () => this.saveSchedule());
        document.getElementById('deleteSchedule').addEventListener('click', () => this.deleteSchedule());
        document.getElementById('addExcludeDate').addEventListener('click', () => this.addExcludeDate());
    }

    async toggleWatering() {
        const btn = document.getElementById('wateringBtn');
        const action = this.wateringActive ? 'stop' : 'start';
        
        try {
            btn.classList.add('loading');
            const response = await window.authManager.makeAuthenticatedRequest('/api/watering', {
                method: 'POST',
                body: JSON.stringify({ action })
            });

            if (!response) return; // Auth manager handled redirect

            const result = await response.json();
            
            if (result.status === 'success') {
                this.wateringActive = !this.wateringActive;
                this.updateWateringButton();
                this.showMessage(result.message, 'success');
                
                // Trigger dashboard update
                if (window.dashboardManager) {
                    window.dashboardManager.updateWateringStatus(this.wateringActive);
                }
            } else {
                this.showMessage(result.message, 'error');
            }
        } catch (error) {
            this.showMessage('Failed to control watering system', 'error');
        } finally {
            btn.classList.remove('loading');
        }
    }

    async togglePumping() {
        const btn = document.getElementById('pumpingBtn');
        const action = this.pumpingActive ? 'stop' : 'start';
        
        try {
            btn.classList.add('loading');
            const response = await window.authManager.makeAuthenticatedRequest('/api/pumping', {
                method: 'POST',
                body: JSON.stringify({ action })
            });

            if (!response) return; // Auth manager handled redirect

            const result = await response.json();
            
            if (result.status === 'success') {
                this.pumpingActive = !this.pumpingActive;
                this.updatePumpingButton();
                this.showMessage(result.message, 'success');
                
                // Trigger dashboard update
                if (window.dashboardManager) {
                    window.dashboardManager.updatePumpingStatus(this.pumpingActive);
                }
            } else {
                this.showMessage(result.message, 'error');
            }
        } catch (error) {
            this.showMessage('Failed to control pumping system', 'error');
        } finally {
            btn.classList.remove('loading');
        }
    }

    updateWateringButton() {
        const btn = document.getElementById('wateringBtn');
        const icon = btn.querySelector('i');
        const text = btn.querySelector('span');
        
        if (this.wateringActive) {
            btn.classList.add('active');
            icon.className = 'fas fa-stop';
            text.textContent = 'Stop Watering';
        } else {
            btn.classList.remove('active');
            icon.className = 'fas fa-tint';
            text.textContent = 'Start Watering';
        }
    }

    updatePumpingButton() {
        const btn = document.getElementById('pumpingBtn');
        const icon = btn.querySelector('i');
        const text = btn.querySelector('span');
        
        if (this.pumpingActive) {
            btn.classList.add('active');
            icon.className = 'fas fa-stop';
            text.textContent = 'Stop Pumping';
        } else {
            btn.classList.remove('active');
            icon.className = 'fas fa-cog';
            text.textContent = 'Start Pumping';
        }
    }

    async loadSchedule() {
        try {
            const response = await window.authManager.makeAuthenticatedRequest('/api/schedule');
            
            if (!response) return; // Auth manager handled redirect
            
            const schedule = await response.json();
            
            this.updateScheduleDisplay(schedule);
            
            if (schedule.watering_time) {
                document.getElementById('wateringTime').value = schedule.watering_time;
            }
            
            this.excludedDates = schedule.excluded_dates || [];
            this.updateExcludedDatesList();
        } catch (error) {
            console.error('Failed to load schedule:', error);
        }
    }

    updateScheduleDisplay(schedule) {
        const statusElement = document.getElementById('scheduleStatus');
        const icon = statusElement.querySelector('i');
        const text = statusElement.querySelector('span');
        
        if (schedule.has_schedule) {
            statusElement.classList.add('has-schedule');
            icon.className = 'fas fa-calendar-check';
            text.textContent = `Scheduled for ${schedule.watering_time} daily`;
        } else {
            statusElement.classList.remove('has-schedule');
            icon.className = 'fas fa-calendar-times';
            text.textContent = 'No schedule set';
        }
    }

    async saveSchedule() {
        const wateringTime = document.getElementById('wateringTime').value;
        
        if (!wateringTime) {
            this.showMessage('Please select a watering time', 'error');
            return;
        }

        try {
            const response = await window.authManager.makeAuthenticatedRequest('/api/schedule', {
                method: 'POST',
                body: JSON.stringify({
                    watering_time: wateringTime,
                    excluded_dates: this.excludedDates
                })
            });

            if (!response) return; // Auth manager handled redirect

            const result = await response.json();
            
            if (result.status === 'success') {
                this.showMessage('Schedule saved successfully', 'success');
                this.loadSchedule(); // Reload to update display
                
                // Update dashboard schedule status
                if (window.dashboardManager) {
                    const wateringTime = document.getElementById('wateringTime').value;
                    window.dashboardManager.updateScheduleStatus(true, wateringTime, this.excludedDates);
                }
            } else {
                this.showMessage(result.message, 'error');
            }
        } catch (error) {
            this.showMessage('Failed to save schedule', 'error');
        }
    }

    async deleteSchedule() {
        if (!confirm('Are you sure you want to delete the current schedule?')) {
            return;
        }

        try {
            const response = await window.authManager.makeAuthenticatedRequest('/api/schedule', {
                method: 'DELETE'
            });

        // Remove existing messages
            if (!response) return;

            const result = await response.json();
            
            if (result.status === 'success') {
                this.showMessage('Schedule deleted successfully', 'success');
                document.getElementById('wateringTime').value = '';
                this.excludedDates = [];
                this.updateExcludedDatesList();
                this.loadSchedule(); // Reload to update display
                
                // Update dashboard schedule status
                if (window.dashboardManager) {
                    window.dashboardManager.updateScheduleStatus(false);
                }
            } else {
                this.showMessage(result.message, 'error');
            }
        } catch (error) {
            this.showMessage('Failed to delete schedule', 'error');
        }
    }

    addExcludeDate() {
        const dateInput = document.getElementById('excludeDate');
        const date = dateInput.value;
        
        if (!date) {
            this.showMessage('Please select a date to exclude', 'error');
            return;
        }
        
        if (this.excludedDates.includes(date)) {
            this.showMessage('This date is already excluded', 'error');
            return;
        }
        
        this.excludedDates.push(date);
        this.updateExcludedDatesList();
        dateInput.value = '';
    }

    removeExcludeDate(date) {
        this.excludedDates = this.excludedDates.filter(d => d !== date);
        this.updateExcludedDatesList();
    }

    updateExcludedDatesList() {
        const listElement = document.getElementById('excludedDatesList');
        listElement.innerHTML = '';
        
        this.excludedDates.forEach(date => {
            const item = document.createElement('div');
            item.className = 'excluded-date-item';
            item.innerHTML = `
                ${this.formatDate(date)}
                <button class="remove-btn" onclick="smartFarm.removeExcludeDate('${date}')">
                    <i class="fas fa-times"></i>
                </button>
            `;
            listElement.appendChild(item);
        });
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }

    showMessage(message, type) {
        const existingMessages = document.querySelectorAll('.success-message, .error-message');
        existingMessages.forEach(msg => msg.remove());
        
        const messageElement = document.createElement('div');
        messageElement.className = `${type}-message`;
        messageElement.textContent = message;
        
        const mainContent = document.querySelector('.main-content');
        mainContent.insertBefore(messageElement, mainContent.firstChild);
        
        setTimeout(() => {
            messageElement.remove();
        }, 5000);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.smartFarm = new SmartFarmController();
});

const style = document.createElement('style');
style.textContent = `
    .control-btn.active {
        transform: scale(0.95);
    }
    
    .control-btn.loading {
        opacity: 0.6;
        pointer-events: none;
    }
    
    .control-btn.loading::after {
        content: '';
        position: absolute;
        width: 20px;
        height: 20px;
        border: 2px solid transparent;
        border-top: 2px solid currentColor;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);
