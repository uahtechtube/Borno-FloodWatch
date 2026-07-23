import sys
import os
import sqlite3
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import Config
from models.ml_engine import BornoFloodMLEngine

def train_and_save():
    print(f"Connecting to database at: {Config.DATABASE_PATH}")
    conn = sqlite3.connect(Config.DATABASE_PATH)
    
    query = "SELECT * FROM weather_observations ORDER BY date ASC"
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("Error: No weather observations found in database. Run seed_data.py first.")
        sys.exit(1)

    print(f"Loaded {len(df)} historical weather observations.")
    engine = BornoFloodMLEngine()
    metrics = engine.train(df)

    print("\n==========================================")
    print("      MODEL TRAINING COMPLETE & SAVED     ")
    print("==========================================")
    print(f" Accuracy           : {metrics['accuracy']}% (Target: >85%)")
    print(f" AUC-ROC Score      : {metrics['auc_roc']} (Target: >0.90)")
    print(f" Precision          : {metrics['precision']}%")
    print(f" Recall (Flood Class): {metrics['recall']}% (Target: >80%)")
    print(f" F1 Score           : {metrics['f1_score']}%")
    print(f" Training Samples   : {metrics['train_samples']}")
    print(f" Test Samples       : {metrics['test_samples']}")
    print("==========================================\n")

if __name__ == '__main__':
    train_and_save()
