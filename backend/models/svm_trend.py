"""
models/svm_trend.py — SVM binary classifier for market regime (Uptrend vs Downtrend).

Input features:
    - 20-day slope of price
    - Distance from EMA20
    - MACD histogram sign
    - ADX (trend strength)
    - Bullish candles % (10-day window)

Output: 1 (UPTREND) / 0 (DOWNTREND)
Target Accuracy: ~70-75%
"""

import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

logger = logging.getLogger(__name__)

SAVED_DIR = Path(__file__).parent / "saved"
MODEL_PATH = SAVED_DIR / "svm_trend_model.pkl"
SCALER_PATH = SAVED_DIR / "svm_trend_scaler.pkl"

SVM_FEATURES = [
    "slope_20", 
    "ema_dist", 
    "macd_hist_sign", 
    "adx", 
    "bullish_pct"
]

TRAIN_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "TATAMOTORS", "SBIN", "BHARTIARTL", "ITC", "AXISBANK"
]

def compute_slope(series: pd.Series, window: int = 20) -> pd.Series:
    """Compute the percentage slope of the price over a rolling window."""
    def get_slope(y):
        if len(y) < 2 or y[0] == 0: return 0
        # Normalize y by its first value to get relative slope
        y_norm = y / y[0]
        x = np.arange(len(y))
        return np.polyfit(x, y_norm, 1)[0] * 100 # Percentage slope per day
    
    return series.rolling(window=window).apply(get_slope, raw=True)

def extract_svm_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate the 5 features required for the SVM Trend Classifier.
    Expects df with: close, open, ema20, macd_diff, adx.
    """
    df = df.copy()
    
    # 1. 20-day slope of price
    df["slope_20"] = compute_slope(df["close"], window=20)
    
    # 2. Position relative to moving average (EMA20 distance %)
    df["ema_dist"] = (df["close"] - df["ema20"]) / df["ema20"] * 100
    
    # 3. MACD histogram sign (1 if positive, 0 otherwise)
    df["macd_hist_sign"] = (df["macd_diff"] > 0).astype(int)
    
    # 4. ADX is already in df from data_fetcher
    
    # 5. Bullish candles % (Close > Open) over 10 days
    df["is_bullish"] = (df["close"] > df["open"]).astype(int)
    df["bullish_pct"] = df["is_bullish"].rolling(window=10).mean() * 100
    
    return df

def build_labels(df: pd.DataFrame) -> pd.Series:
    """
    Label UPTREND (1) if Close > 20-day SMA, else DOWNTREND (0).
    A simple but effective regime proxy for training.
    """
    sma20 = df["close"].rolling(window=20).mean()
    return (df["close"] > sma20).astype(int)

def train_svm_model():
    """Fetch history, compute features, train SVM, and save."""
    from services.data_fetcher import fetch_stock_history
    
    SAVED_DIR.mkdir(parents=True, exist_ok=True)
    
    all_data = []
    for sym in TRAIN_SYMBOLS:
        try:
            logger.info(f"Fetching data for training: {sym}")
            df = fetch_stock_history(sym, period="2y")
            df = extract_svm_features(df)
            df["label"] = build_labels(df)
            
            # Drop rows with NaNs (from rolling windows)
            df = df.dropna(subset=SVM_FEATURES + ["label"])
            all_data.append(df[SVM_FEATURES + ["label"]])
        except Exception as e:
            logger.warning(f"Failed to process {sym}: {e}")
            
    if not all_data:
        logger.error("No data collected for training.")
        return
        
    combined = pd.concat(all_data, ignore_index=True)
    X = combined[SVM_FEATURES].values
    y = combined["label"].values
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # RBF kernel usually works best for non-linear trend patterns
    model = SVC(kernel="rbf", C=1.0, probability=True, random_state=42)
    model.fit(X_train_scaled, y_train)
    
    acc = accuracy_score(y_test, model.predict(X_test_scaled))
    logger.info(f"SVM Trend Classifier Accuracy: {acc:.2%}")
    
    joblib.dump(model, str(MODEL_PATH))
    joblib.dump(scaler, str(SCALER_PATH))
    logger.info(f"SVM Model saved to {MODEL_PATH}")

def load_svm_model():
    """Load model and scaler, training if necessary."""
    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        logger.info("SVM model not found. Training...")
        train_svm_model()
        
    model = joblib.load(str(MODEL_PATH))
    scaler = joblib.load(str(SCALER_PATH))
    return model, scaler

def predict_trend(model, scaler, df: pd.DataFrame) -> dict:
    """
    Predict trend for the latest row in the dataframe.
    """
    df_feat = extract_svm_features(df)
    latest = df_feat.iloc[-1:]
    
    X = latest[SVM_FEATURES].values
    X_scaled = scaler.transform(X)
    
    trend_val = int(model.predict(X_scaled)[0])
    prob = model.predict_proba(X_scaled)[0][trend_val]
    
    adx_val = float(latest["adx"].iloc[0])
    strength = "STRONG" if adx_val > 25 else "WEAK"
    
    return {
        "trend": "UPTREND" if trend_val == 1 else "DOWNTREND",
        "trend_value": trend_val,
        "probability": round(float(prob), 4),
        "strength": strength,
        "adx": round(adx_val, 2)
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    train_svm_model()
