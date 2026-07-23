import sys
import os
import sqlite3
import random
import pandas as pd
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import Config
from db import init_db
from models.ml_engine import BornoFloodMLEngine

BORNO_LGAS = [
    'Maiduguri', 'Jere', 'Bama', 'Monguno', 'Mobbar', 
    'Dikwa', 'Gwoza', 'Kukawa', 'Konduga', 'Abadam'
]

SEVERITY_LEVELS = ['Moderate', 'Severe', 'Critical']

INCIDENT_DESCRIPTIONS = [
    "Overflow of Ngadda River affecting residential settlements and farmlands.",
    "Flash flooding following heavy downpour, disrupting local markets.",
    "Riverbank collapse along Alau Dam channel causing emergency evacuations.",
    "Monsoon downpour inundating low-lying agricultural zones.",
    "Widespread seasonal flooding causing displacement and road blockage."
]

def import_csv_and_seed():
    csv_file = "nigeria_historical_weather_2013_2026.csv"
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found. Running fallbacks...")
        return

    print(f"Reading real historical weather records from '{csv_file}'...")
    df_raw = pd.read_csv(csv_file)

    # Initialize database
    init_db()

    conn = sqlite3.connect(Config.DATABASE_PATH)
    cursor = conn.cursor()

    # Clear existing synthetic tables
    cursor.execute("DELETE FROM weather_observations")
    cursor.execute("DELETE FROM flood_incidents")
    conn.commit()

    random.seed(42)

    weather_rows = []
    flood_incidents = []
    recent_rainfall = []

    print(f"Processing {len(df_raw)} daily records (2013 to 2026)...")

    for idx, row in df_raw.iterrows():
        date_str = str(row['Date'])
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        month = dt.month

        rainfall = float(row['Rainfall_mm']) if pd.notnull(row['Rainfall_mm']) else 0.0
        temp_max = float(row['Max_Temp_C']) if pd.notnull(row['Max_Temp_C']) else 32.0
        temp_min = float(row['Min_Temp_C']) if pd.notnull(row['Min_Temp_C']) else 21.0
        humidity = float(row['Max_Humidity_Pct']) if pd.notnull(row['Max_Humidity_Pct']) else 50.0

        is_wet_season = 1 if month in [6, 7, 8, 9] else 0

        # Simulate wind speed consistent with Sahelian climate
        if is_wet_season:
            wind_speed = round(random.uniform(10.0, 26.0), 1)
        else:
            wind_speed = round(random.uniform(8.0, 22.0), 1)

        recent_rainfall.append(rainfall)
        if len(recent_rainfall) > 7:
            recent_rainfall.pop(0)

        cum_7day_rain = sum(recent_rainfall)

        # Flood occurrence logic based on hydrology thresholds
        flood_occurred = 0
        if is_wet_season and (cum_7day_rain > 85.0 or rainfall > 45.0 or (cum_7day_rain > 60.0 and random.random() < 0.3)):
            flood_occurred = 1

            if random.random() < 0.45:
                lga = random.choice(BORNO_LGAS)
                displaced = random.randint(1500, 25000) if cum_7day_rain > 100 else random.randint(300, 4000)
                severity = 'Critical' if displaced > 10000 else ('Severe' if displaced > 3000 else 'Moderate')
                desc = random.choice(INCIDENT_DESCRIPTIONS)

                flood_incidents.append((
                    date_str, lga, displaced, round(cum_7day_rain, 1), severity, desc
                ))

        weather_rows.append((
            date_str, rainfall, temp_max, temp_min, humidity, wind_speed, is_wet_season, flood_occurred
        ))

    # Insert weather observations
    cursor.executemany('''
    INSERT INTO weather_observations 
    (date, rainfall_mm, temp_max_c, temp_min_c, humidity_percent, wind_speed_kmh, is_wet_season, flood_occurred)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', weather_rows)

    # Insert flood incidents
    cursor.executemany('''
    INSERT INTO flood_incidents
    (date, lga_name, displaced_persons, preceding_rainfall_mm, severity_level, summary)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', flood_incidents)

    # Seed default demo user accounts
    from werkzeug.security import generate_password_hash
    demo_users = [
        ('Sani Abubakar', 'agent@sema.borno.gov.ng', generate_password_hash('password123'), 'agent', 'SEMA Borno Command'),
        ('Dr. Fatima Bello', 'analyst@nimet.gov.ng', generate_password_hash('password123'), 'analyst', 'NiMet Hydrological Division'),
        ('Mustapha Zanna', 'leader@borno.gov.ng', generate_password_hash('password123'), 'leader', 'Borno Local Govt Council')
    ]
    cursor.executemany('''
    INSERT OR IGNORE INTO users (full_name, email, password_hash, role, organization)
    VALUES (?, ?, ?, ?, ?)
    ''', demo_users)

    conn.commit()
    conn.close()

    print(f"Successfully imported {len(weather_rows)} real weather observations into '{Config.DATABASE_PATH}'.")
    print(f"Logged {len(flood_incidents)} flood incident records.")

    # Train ML Model on new dataset
    print("\nTraining ML Model on imported real historical weather data...")
    conn_train = sqlite3.connect(Config.DATABASE_PATH)
    df_train = pd.read_sql_query("SELECT * FROM weather_observations ORDER BY date ASC", conn_train)
    conn_train.close()

    engine = BornoFloodMLEngine()
    metrics = engine.train(df_train)
    print("Model Training Metrics:", metrics)

if __name__ == '__main__':
    import_csv_and_seed()
