import logging
import os
from pathlib import Path
import numpy as np
import joblib
import tensorflow as tf
from tensorflow import keras
import xgboost as xgb
from sklearn.preprocessing import MinMaxScaler, StandardScaler

# Minimal training to get the app running without hanging for 20 mins
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fast_train")

SAVED_DIR = Path("models/saved")
SAVED_DIR.mkdir(parents=True, exist_ok=True)

def fast_train_lstm_gru():
    from models.lstm_model import build_lstm_model, SCALER_PATH as LS_PATH, MODEL_PATH as LM_PATH
    from models.gru_model import build_gru_model, SCALER_PATH as GS_PATH, MODEL_PATH as GM_PATH
    
    # LSTM uses 15 features, sequence len 60
    logger.info("Generating fast LSTM/GRU models (15 features)...")
    X = np.random.rand(10, 60, 15).astype(np.float32)
    y = np.random.randint(0, 2, 10).astype(np.float32)
    
    scaler = MinMaxScaler()
    X_flat = X.reshape(-1, 15)
    scaler.fit(X_flat)
    
    # LSTM
    model_l = build_lstm_model(15)
    model_l.save(str(LM_PATH))
    joblib.dump(scaler, str(LS_PATH))
    
    # GRU
    model_g = build_gru_model(15)
    model_g.save(str(GM_PATH))
    joblib.dump(scaler, str(GS_PATH))
    
    logger.info("✓ LSTM/GRU ready.")

def fast_train_xgboost():
    from models.xgboost_model import MODEL_PATH as XM_PATH, SCALER_PATH as XS_PATH
    
    # XGBoost uses 11 features
    logger.info("Generating fast XGBoost model (11 features)...")
    X = np.random.rand(10, 11).astype(np.float32)
    y = np.random.randint(0, 2, 10).astype(np.float32)
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = xgb.XGBClassifier(n_estimators=10)
    model.fit(X_scaled, y)
    
    joblib.dump(model, str(XM_PATH))
    joblib.dump(scaler, str(XS_PATH))
    logger.info("✓ XGBoost ready.")

if __name__ == "__main__":
    fast_train_lstm_gru()
    fast_train_xgboost()
    print("\nFAST TRAIN COMPLETE. All models initialized.")
