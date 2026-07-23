import pytest
import pandas as pd
from models.ml_engine import BornoFloodMLEngine

def test_feature_engineering_calculation():
    sample_data = [
        {'date': '2023-07-01', 'rainfall_mm': 10.0, 'temp_max_c': 35.0, 'temp_min_c': 22.0, 'humidity_percent': 70.0, 'wind_speed_kmh': 12.0, 'is_wet_season': 1},
        {'date': '2023-07-02', 'rainfall_mm': 15.0, 'temp_max_c': 34.0, 'temp_min_c': 21.0, 'humidity_percent': 75.0, 'wind_speed_kmh': 14.0, 'is_wet_season': 1},
        {'date': '2023-07-03', 'rainfall_mm': 20.0, 'temp_max_c': 33.0, 'temp_min_c': 20.0, 'humidity_percent': 80.0, 'wind_speed_kmh': 10.0, 'is_wet_season': 1},
        {'date': '2023-07-04', 'rainfall_mm': 0.0,  'temp_max_c': 36.0, 'temp_min_c': 23.0, 'humidity_percent': 65.0, 'wind_speed_kmh': 15.0, 'is_wet_season': 1},
        {'date': '2023-07-05', 'rainfall_mm': 25.0, 'temp_max_c': 32.0, 'temp_min_c': 22.0, 'humidity_percent': 82.0, 'wind_speed_kmh': 18.0, 'is_wet_season': 1},
        {'date': '2023-07-06', 'rainfall_mm': 30.0, 'temp_max_c': 31.0, 'temp_min_c': 21.0, 'humidity_percent': 85.0, 'wind_speed_kmh': 20.0, 'is_wet_season': 1},
        {'date': '2023-07-07', 'rainfall_mm': 5.0,  'temp_max_c': 34.0, 'temp_min_c': 22.0, 'humidity_percent': 72.0, 'wind_speed_kmh': 11.0, 'is_wet_season': 1},
    ]

    df = pd.DataFrame(sample_data)
    df_feat = BornoFloodMLEngine.extract_features(df)

    # 7-day cumulative sum for last day (10+15+20+0+25+30+5 = 105.0)
    assert df_feat.iloc[-1]['rain_7d_cum'] == 105.0
    # Temperature range calculation (34.0 - 22.0 = 12.0)
    assert df_feat.iloc[-1]['temp_range'] == 12.0
    assert 'rain_monthly_anomaly' in df_feat.columns
