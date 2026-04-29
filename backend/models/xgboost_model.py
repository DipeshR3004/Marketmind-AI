"""
models/xgboost_model.py — XGBoost binary classifier for uptrend prediction.

Input features:
    RSI(14), MACD, MACD Signal, BB Upper, BB Lower,
    EMA20, EMA50, SMA200, Volume Change %, FII Net, News Sentiment Score

Target: 1 if price rises >2% in 10 days, else 0.
Train:  python models/xgboost_model.py
Saved:  models/saved/xgboost_model.pkl  +  models/saved/xgb_scaler.pkl
"""

import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

import xgboost as xgb
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report

logger = logging.getLogger(__name__)

SAVED_DIR = Path(__file__).parent / "saved"
MODEL_PATH = SAVED_DIR / "xgboost_model.pkl"
SCALER_PATH = SAVED_DIR / "xgb_scaler.pkl"

TRAIN_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "HINDUNILVR", "KOTAKBANK", "AXISBANK", "BHARTIARTL", "ITC",
    "BAJFINANCE", "SBIN", "WIPRO", "SUNPHARMA", "TATAMOTORS",
    "ADANIENT", "NTPC", "ONGC", "MARUTI", "HCLTECH",
]

FEATURE_COLS = [
    "rsi14", "macd", "macd_signal",
    "bb_upper", "bb_lower",
    "ema20", "ema50", "sma200",
    "volume_change_pct",
    "fii_net",      # 0.0 at training time
    "sentiment",    # 0.0 at training time
]


# ─── Model Builder ───────────────────────────────────────────────────────────

def build_xgboost_model() -> xgb.XGBClassifier:
    """
    Instantiate a tuned XGBoost classifier for financial time-series data.

    Returns:
        Configured (not yet trained) XGBClassifier.
    """
    return xgb.XGBClassifier(
        n_estimators=400,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        min_child_weight=5,
        gamma=1,
        reg_alpha=0.1,
        reg_lambda=1.0,
        use_label_encoder=False,
        eval_metric="auc",
        random_state=42,
        n_jobs=-1,
    )


# ─── Training ────────────────────────────────────────────────────────────────

def train_xgboost_model() -> None:
    """
    Collect tabular feature rows from 20 NSE stocks (3 years each),
    train the XGBoost model, and save model + scaler to disk.
    """
    from services.data_fetcher import fetch_stock_history, build_labels

    SAVED_DIR.mkdir(parents=True, exist_ok=True)

    rows = []

    for sym in TRAIN_SYMBOLS:
        try:
            df = fetch_stock_history(sym, period="3y")
            labels = build_labels(df, forward_days=10, threshold=0.02)

            # Add placeholder columns used at inference
            df = df.copy()
            df["fii_net"] = 0.0
            df["sentiment"] = 0.0
            df["label"] = labels

            df = df.dropna(subset=FEATURE_COLS + ["label"])
            df = df.iloc[:-10]  # Remove rows where future label isn't valid

            rows.append(df[FEATURE_COLS + ["label"]])
            logger.info(f"  {sym}: {len(df)} rows")
        except Exception as exc:
            logger.warning(f"  Skipping {sym}: {exc}")

    combined = pd.concat(rows, ignore_index=True)
    combined = combined.replace([np.inf, -np.inf], np.nan).dropna()

    X = combined[FEATURE_COLS].values.astype(np.float32)
    y = combined["label"].values.astype(int)

    logger.info(f"Total samples: {len(X)} | Class balance: {y.mean():.2%} positive")

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.15, stratify=y, random_state=42
    )

    model = build_xgboost_model()
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=50,
    )

    y_pred_proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_pred_proba)
    print(classification_report(y_test, model.predict(X_test)))
    logger.info(f"XGBoost test AUC: {auc:.4f}")

    joblib.dump(model, str(MODEL_PATH))
    joblib.dump(scaler, str(SCALER_PATH))
    logger.info(f"XGBoost saved to {MODEL_PATH}")


# ─── Load ────────────────────────────────────────────────────────────────────

def load_xgboost_model():
    """
    Load saved XGBoost model and scaler.  Trains automatically if missing.

    Returns:
        (xgb_model, scaler) tuple.
    """
    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        logger.info("XGBoost model not found — training now…")
        train_xgboost_model()

    model = joblib.load(str(MODEL_PATH))
    scaler = joblib.load(str(SCALER_PATH))
    logger.info("XGBoost model loaded.")
    return model, scaler


# ─── Inference ──────────────────────────────────────────────────────────────

def predict_xgboost(model, scaler, features: np.ndarray) -> float:
    """
    Run inference with the XGBoost model on extracted feature vector.

    Args:
        model:    Loaded XGBClassifier.
        scaler:   Fitted StandardScaler.
        features: 1-D numpy array of shape (11,) matching FEATURE_COLS order.

    Returns:
        Uptrend probability as float 0.0–1.0.
    """
    X = features.reshape(1, -1).astype(np.float32)
    X_scaled = scaler.transform(X)
    prob = float(model.predict_proba(X_scaled)[0][1])
    return round(prob, 4)


# ─── CLI entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
    train_xgboost_model()
    print("XGBoost training complete.")
