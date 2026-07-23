import pytest
from models.ml_engine import BornoFloodMLEngine

def test_risk_classification():
    assert BornoFloodMLEngine.classify_risk_level(0.15)['level'] == 'Low'
    assert BornoFloodMLEngine.classify_risk_level(0.45)['level'] == 'Moderate'
    assert BornoFloodMLEngine.classify_risk_level(0.85)['level'] == 'High'

def test_probability_range():
    engine = BornoFloodMLEngine()
    sample_features = {
        'rainfall_mm': 15.0,
        'rain_7d_cum': 45.0,
        'rain_14d_lag': 20.0,
        'rain_monthly_anomaly': 5.0,
        'is_wet_season': 1,
        'temp_range': 12.0,
        'humidity_percent': 75.0,
        'wind_speed_kmh': 14.0
    }
    
    if engine.model is not None:
        prob = engine.predict_probability(sample_features)
        assert 0.0 <= prob <= 1.0
