import sys
import os
import sqlite3
import random
import pandas as pd
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import Config
from db import init_db

BORNO_LGAS = [
    'Maiduguri', 'Jere', 'Bama', 'Monguno', 'Mobbar', 
    'Dikwa', 'Gwoza', 'Kukawa', 'Konduga', 'Abadam'
]

SEVERITY_LEVELS = ['Moderate', 'Severe', 'Critical']

INCIDENT_DESCRIPTIONS = [
    "Overflow of Ngadda River affecting residential settlements and farmlands.",
    "Flash flooding following multi-day torrential rainfall, disrupting local markets.",
    "Riverbank collapse along Alau Dam channel causing emergency evacuations.",
    "Heavy monsoon downpour inundating low-lying agricultural zones.",
    "Widespread seasonal flooding causing displacement and road blockage."
]

def seed_database_from_csv():
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'nigeria_historical_weather_2013_2026.csv')
    if not os.path.exists(csv_path):
        print(f"Error: Dataset CSV file not found at {csv_path}")
        sys.exit(1)

    print(f"Reading historical weather dataset from: {csv_path}")
    df_raw = pd.read_csv(csv_path)

    print(f"Initializing database at: {Config.DATABASE_PATH}")
    init_db()

    conn = sqlite3.connect(Config.DATABASE_PATH)
    cursor = conn.cursor()

    # Clear existing tables for fresh ingestion
    cursor.execute("DELETE FROM weather_observations")
    cursor.execute("DELETE FROM flood_incidents")
    conn.commit()

    random.seed(42)

    # Sort chronologically by date
    df_raw['Date'] = pd.to_datetime(df_raw['Date'])
    df_raw = df_raw.sort_values('Date').reset_index(drop=True)

    weather_rows = []
    flood_incidents = []
    recent_rainfall = []

    print(f"Processing {len(df_raw)} records from 2013 to 2026...")

    for idx, row in df_raw.iterrows():
        date_dt = row['Date']
        date_str = date_dt.strftime('%Y-%m-%d')
        month = date_dt.month

        rainfall = float(row['Rainfall_mm'])
        temp_max = float(row['Max_Temp_C'])
        temp_min = float(row['Min_Temp_C'])
        humidity = float(row['Max_Humidity_Pct'])
        
        # Wind speed estimation (realistic seasonal variation 8 - 25 km/h)
        is_wet_season = 1 if month in [6, 7, 8, 9] else 0
        wind_speed = round(random.uniform(10.0, 26.0) if is_wet_season else random.uniform(8.0, 18.0), 1)

        # Track 7-day cumulative rainfall for flood evaluation
        recent_rainfall.append(rainfall)
        if len(recent_rainfall) > 7:
            recent_rainfall.pop(0)

        cum_7day_rain = sum(recent_rainfall)

        # Flood occurrence determination based on real rainfall telemetry
        flood_occurred = 0
        if is_wet_season and (cum_7day_rain > 75.0 or rainfall > 45.0):
            flood_occurred = 1

            # Log incident for significant flood events
            if random.random() < 0.4:
                lga = random.choice(BORNO_LGAS)
                displaced = random.randint(10000, 35000) if cum_7day_rain > 100 else random.randint(500, 4500)
                severity = 'Critical' if displaced > 12000 else ('Severe' if displaced > 3000 else 'Moderate')
                desc = random.choice(INCIDENT_DESCRIPTIONS)

                flood_incidents.append((
                    date_str, lga, displaced, round(cum_7day_rain, 1), severity, desc
                ))

        weather_rows.append((
            date_str, rainfall, temp_max, temp_min, humidity, wind_speed, is_wet_season, flood_occurred
        ))

    # Insert weather observations into SQLite
    cursor.executemany('''
    INSERT INTO weather_observations 
    (date, rainfall_mm, temp_max_c, temp_min_c, humidity_percent, wind_speed_kmh, is_wet_season, flood_occurred)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', weather_rows)

    # Insert flood incident logs
    cursor.executemany('''
    INSERT INTO flood_incidents
    (date, lga_name, displaced_persons, preceding_rainfall_mm, severity_level, summary)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', flood_incidents)

    conn.commit()
    conn.close()

    print(f"Successfully ingested {len(weather_rows)} records (2013-2026) and created {len(flood_incidents)} flood incident logs.")

if __name__ == '__main__':
    seed_database_from_csv()
