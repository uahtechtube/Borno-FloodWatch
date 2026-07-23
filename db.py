import os
import sqlite3
from flask import g
from config import Config

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            Config.DATABASE_PATH,
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    db = get_db()
    cur = db.execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def init_db():
    db = sqlite3.connect(Config.DATABASE_PATH)
    cursor = db.cursor()
    
    base_dir = os.path.abspath(os.path.dirname(__file__))
    schema_path = os.path.join(base_dir, 'schema.sql')
    if os.path.exists(schema_path):
        with open(schema_path, 'r', encoding='utf-8') as f:
            cursor.executescript(f.read())
    else:
        # Fallback table definitions
        cursor.execute('''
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
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS flood_incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            lga_name TEXT NOT NULL,
            displaced_persons INTEGER NOT NULL,
            preceding_rainfall_mm REAL NOT NULL,
            severity_level TEXT NOT NULL,
            summary TEXT
        );
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'agent',
            organization TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        ''')

    db.commit()
    db.close()
