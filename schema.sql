-- Relational Database Schema for Borno State Flood Forecasting System

CREATE TABLE IF NOT EXISTS weather_observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT UNIQUE NOT NULL,
    rainfall_mm REAL NOT NULL,
    temp_max_c REAL NOT NULL,
    temp_min_c REAL NOT NULL,
    humidity_percent REAL NOT NULL,
    wind_speed_kmh REAL NOT NULL,
    is_wet_season INTEGER NOT NULL,
    flood_occurred INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS flood_incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    lga_name TEXT NOT NULL,
    displaced_persons INTEGER NOT NULL,
    preceding_rainfall_mm REAL NOT NULL,
    severity_level TEXT NOT NULL,
    summary TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'agent',
    organization TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_weather_date ON weather_observations(date);
CREATE INDEX IF NOT EXISTS idx_incidents_lga ON flood_incidents(lga_name);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
