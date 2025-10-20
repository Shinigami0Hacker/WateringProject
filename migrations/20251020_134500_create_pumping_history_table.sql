-- Migration: create_pumping_history_table
-- Description: Create pumping history table to track all pumping activities
-- Created: 2025-10-20T13:45:00
-- Create indexes for better performance

-- Create pumping_history table
CREATE TABLE IF NOT EXISTS pumping_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action VARCHAR(10) NOT NULL,  -- 'start' or 'stop'
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duration_minutes REAL,  -- Duration if it's a stop action
    water_level_before INTEGER,  -- Water level before action
    water_level_after INTEGER,  -- Water level after action
    notes TEXT,  -- Additional notes
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pumping_history_timestamp ON pumping_history(timestamp);
CREATE INDEX IF NOT EXISTS idx_pumping_history_action ON pumping_history(action);
CREATE INDEX IF NOT EXISTS idx_pumping_history_created_at ON pumping_history(created_at);

CREATE TABLE IF NOT EXISTS watering_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action VARCHAR(10) NOT NULL,  -- 'start' or 'stop'
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duration_minutes REAL,  -- Duration if it's a stop action
    water_level_before INTEGER,  -- Water level before action
    water_level_after INTEGER,  -- Water level after action
    notes TEXT,  -- Additional notes
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for watering history
CREATE INDEX IF NOT EXISTS idx_watering_history_timestamp ON watering_history(timestamp);
CREATE INDEX IF NOT EXISTS idx_watering_history_action ON watering_history(action);
CREATE INDEX IF NOT EXISTS idx_watering_history_created_at ON watering_history(created_at);

-- Create system_status table
CREATE TABLE IF NOT EXISTS system_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pumping_active BOOLEAN NOT NULL DEFAULT 0,
    watering_active BOOLEAN NOT NULL DEFAULT 0,
    float_sensor_status BOOLEAN NOT NULL DEFAULT 1,
    water_level INTEGER NOT NULL DEFAULT 3,
    last_updated DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create watering_schedule table
CREATE TABLE IF NOT EXISTS watering_schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    watering_time VARCHAR(5) NOT NULL,  -- 'HH:MM' format
    excluded_dates TEXT,  -- JSON string of excluded dates
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create migrations tracking table
CREATE TABLE IF NOT EXISTS migrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    migration_name VARCHAR(255) UNIQUE NOT NULL,
    applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Insert initial system status
INSERT OR IGNORE INTO system_status (id, pumping_active, watering_active, float_sensor_status, water_level, last_updated)
VALUES (1, 0, 0, 1, 3, CURRENT_TIMESTAMP);
