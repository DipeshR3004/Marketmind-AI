import sys
import os
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.metrics import accuracy_score

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.svm_trend import load_svm_model, SVM_FEATURES, extract_svm_features, build_labels
from services.data_fetcher import fetch_stock_history

def debug_svm():
    model_path = Path("models/saved/svm_trend_model.pkl")
    scaler_path = Path("models/saved/svm_trend_scaler.pkl")
    
    # This will trigger training automatically if pkl files are missing
    model, scaler = load_svm_model()
    
    symbols = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ZOMATO"]
    
    for sym in symbols:
        print(f"\n--- Debugging {sym} ---")
        df = fetch_stock_history(sym, period="1y")
        df_feat = extract_svm_features(df)
        df_feat["label"] = build_labels(df_feat)
        
        # Latest row
        latest = df_feat.iloc[-1:]
        X = latest[SVM_FEATURES].values
        X_scaled = scaler.transform(X)
        
        pred = model.predict(X_scaled)[0]
        probs = model.predict_proba(X_scaled)[0]
        
        print(f"Features (unscaled): {latest[SVM_FEATURES].to_dict('records')[0]}")
        print(f"Features (scaled): {X_scaled}")
        print(f"Prediction: {pred} (1=UP, 0=DOWN)")
        print(f"Probabilities: {probs}")
        print(f"Actual Label (latest): {latest['label'].iloc[0]}")

if __name__ == "__main__":
    debug_svm()
