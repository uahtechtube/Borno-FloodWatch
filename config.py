import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'borno-weather-flood-predictive-key-2026')
    DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'weather_forecast.db'))
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'trained_model.joblib')
    METRICS_PATH = os.path.join(BASE_DIR, 'models', 'model_metrics.json')
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')
