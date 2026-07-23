import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score, f1_score

class BornoFloodMLEngine:
    FEATURE_COLS = [
        'rainfall_mm',
        'rain_7d_cum',
        'rain_14d_lag',
        'rain_monthly_anomaly',
        'is_wet_season',
        'temp_range',
        'humidity_percent',
        'wind_speed_kmh'
    ]

    def __init__(self, model_path=None, metrics_path=None):
        from config import Config
        self.model_path = model_path or Config.MODEL_PATH
        self.metrics_path = metrics_path or Config.METRICS_PATH
        self.model = None
        self.metrics = None
        self._load_model_if_exists()

    def _load_model_if_exists(self):
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
            except Exception as e:
                print(f"Warning: Could not load model from {self.model_path}: {e}")
        
        if os.path.exists(self.metrics_path):
            try:
                with open(self.metrics_path, 'r') as f:
                    self.metrics = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load metrics: {e}")

    @staticmethod
    def extract_features(df):
        """
        Engineers ML features from daily weather observations dataframe.
        Expected input df sorted chronologically by date.
        """
        df = df.copy()
        
        # 1. 7-day cumulative rainfall
        df['rain_7d_cum'] = df['rainfall_mm'].rolling(window=7, min_periods=1).sum()
        
        # 2. 14-day lagged rainfall (rainfall sum from 14 days ago to 8 days ago)
        rain_14d_total = df['rainfall_mm'].rolling(window=14, min_periods=1).sum()
        df['rain_14d_lag'] = (rain_14d_total - df['rain_7d_cum']).clip(lower=0.0)

        # 3. Monthly rainfall anomaly (current month rain vs baseline mean for that month)
        df['month'] = pd.to_datetime(df['date']).dt.month
        monthly_means = df.groupby('month')['rainfall_mm'].transform('mean')
        df['rain_monthly_anomaly'] = df['rainfall_mm'] - monthly_means

        # 4. Temperature range
        df['temp_range'] = df['temp_max_c'] - df['temp_min_c']

        return df

    def train(self, df):
        """
        Trains GradientBoostingClassifier on preprocessed feature dataframe.
        """
        df_feat = self.extract_features(df)
        
        X = df_feat[self.FEATURE_COLS]
        y = df_feat['flood_occurred']

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.25, random_state=42, stratify=y
        )

        model = GradientBoostingClassifier(
            n_estimators=120,
            learning_rate=0.08,
            max_depth=4,
            random_state=42
        )

        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        acc = float(accuracy_score(y_test, y_pred))
        auc = float(roc_auc_score(y_test, y_prob))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))

        metrics = {
            'accuracy': round(acc * 100, 2),
            'auc_roc': round(auc, 3),
            'precision': round(prec * 100, 2),
            'recall': round(rec * 100, 2),
            'f1_score': round(f1 * 100, 2),
            'train_samples': len(X_train),
            'test_samples': len(X_test)
        }

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(model, self.model_path)
        
        with open(self.metrics_path, 'w') as f:
            json.dump(metrics, f, indent=2)

        self.model = model
        self.metrics = metrics
        return metrics

    def predict_probability(self, feature_dict):
        """
        Predict flood probability (0.0 to 1.0) for a single feature dictionary or dataframe.
        """
        if self.model is None:
            self._load_model_if_exists()
            if self.model is None:
                raise ValueError("Model is not trained yet. Call train() or run train_model.py")

        if isinstance(feature_dict, dict):
            X_df = pd.DataFrame([feature_dict])[self.FEATURE_COLS]
        elif isinstance(feature_dict, pd.DataFrame):
            X_df = feature_dict[self.FEATURE_COLS]
        else:
            raise ValueError("Input must be a dictionary or DataFrame")

        probs = self.model.predict_proba(X_df)[:, 1]
        return float(probs[0]) if isinstance(feature_dict, dict) else probs.tolist()

    @staticmethod
    def classify_risk_level(probability):
        """
        Traffic-light risk classification:
        - Green (< 30%): Low Risk
        - Amber (30% - 60%): Moderate Risk
        - Red (> 60%): High Risk
        """
        if probability < 0.30:
            return {'level': 'Low', 'color': 'green', 'badge_class': 'badge-low'}
        elif probability <= 0.60:
            return {'level': 'Moderate', 'color': 'amber', 'badge_class': 'badge-moderate'}
        else:
            return {'level': 'High', 'color': 'red', 'badge_class': 'badge-high'}
