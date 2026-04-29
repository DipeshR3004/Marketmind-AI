"""
models/gru_model.py — GRU model for uptrend probability prediction.

Architecture:
    Input (60, n_features)
    → GRU(128, return_sequences=True)
    → GRU(64)
    → Dense(32, relu)
    → Dense(1, sigmoid)

Train via:  python models/gru_model.py
Saved to:   models/saved/gru_model.keras  +  models/saved/gru_scaler.pkl

Compatible with TensorFlow 2.20+ / Keras 3.
"""

import logging
import numpy as np
import joblib
from pathlib import Path

logger = logging.getLogger(__name__)

# ─── Try importing TensorFlow (not available on Python 3.14) ─────────────────
try:
    import tensorflow as tf
    from tensorflow import keras
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False
    logger.warning("TensorFlow not available (Python 3.14 not supported). GRU model will return mock predictions.")

from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split

SAVED_DIR = Path(__file__).parent / "saved"
MODEL_PATH = SAVED_DIR / "gru_model.keras"
SCALER_PATH = SAVED_DIR / "gru_scaler.pkl"
SEQUENCE_LEN = 60

TRAIN_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "HINDUNILVR", "KOTAKBANK", "AXISBANK", "BHARTIARTL", "ITC",
    "BAJFINANCE", "SBIN", "WIPRO", "SUNPHARMA", "TATAMOTORS",
    "ADANIENT", "NTPC", "ONGC", "MARUTI", "HCLTECH",
]


# ─── Model Builder ───────────────────────────────────────────────────────────

def build_gru_model(n_features: int = 15):
    if not HAS_TENSORFLOW:
        raise RuntimeError("TensorFlow is not installed. Cannot build GRU model on Python 3.14.")

    inputs = keras.Input(shape=(SEQUENCE_LEN, n_features), name="gru_input")
    x = keras.layers.GRU(128, return_sequences=True, name="gru_128")(inputs)
    x = keras.layers.GRU(64, name="gru_64")(x)
    x = keras.layers.Dense(32, activation="relu", name="dense_32")(x)
    x = keras.layers.Dropout(0.2)(x)
    outputs = keras.layers.Dense(1, activation="sigmoid", name="output")(x)

    model = keras.Model(inputs=inputs, outputs=outputs, name="gru_model")
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=3e-4),
        loss="binary_crossentropy",
        metrics=["accuracy", keras.metrics.AUC(name="auc")],
    )
    return model


# ─── Training ────────────────────────────────────────────────────────────────

def train_gru_model() -> None:
    if not HAS_TENSORFLOW:
        raise RuntimeError("TensorFlow is not installed. Cannot train GRU model on Python 3.14.")

    from services.data_fetcher import fetch_stock_history, build_labels, SEQUENCE_FEATURES

    SAVED_DIR.mkdir(parents=True, exist_ok=True)
    X_all, y_all = [], []

    for sym in TRAIN_SYMBOLS:
        try:
            df = fetch_stock_history(sym, period="3y")
            labels = build_labels(df, forward_days=10, threshold=0.02)
            cols = [c for c in SEQUENCE_FEATURES if c in df.columns]
            arr = df[cols].values
            lbl = labels.values
            for i in range(SEQUENCE_LEN, len(arr) - 10):
                X_all.append(arr[i - SEQUENCE_LEN:i])
                y_all.append(lbl[i])
            logger.info(f"  Loaded {sym}: {len(df)} rows")
        except Exception as exc:
            logger.warning(f"  Skipping {sym}: {exc}")

    if len(X_all) < 500:
        raise RuntimeError("Not enough training data for GRU model.")

    X = np.array(X_all, dtype=np.float32)
    y = np.array(y_all, dtype=np.float32)

    scaler = MinMaxScaler()
    X_flat = X.reshape(-1, X.shape[-1])
    X_flat_scaled = scaler.fit_transform(X_flat)
    X = X_flat_scaled.reshape(X.shape)

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.15, shuffle=True, random_state=42)
    model = build_gru_model(n_features=X.shape[-1])

    callbacks = [
        keras.callbacks.EarlyStopping(monitor="val_auc", patience=5, restore_best_weights=True, mode="max"),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-6),
    ]

    logger.info(f"Training GRU on {len(X_train)} sequences …")
    model.fit(X_train, y_train, validation_data=(X_val, y_val), epochs=30, batch_size=64, callbacks=callbacks, verbose=1)
    model.save(str(MODEL_PATH))
    joblib.dump(scaler, str(SCALER_PATH))
    logger.info(f"GRU model saved to {MODEL_PATH}")


# ─── Load ────────────────────────────────────────────────────────────────────

def load_gru_model():
    if not HAS_TENSORFLOW:
        logger.warning("TensorFlow not available — GRU model disabled.")
        return None, None

    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        logger.info("GRU model not found — training now…")
        train_gru_model()

    model = keras.models.load_model(str(MODEL_PATH))
    scaler = joblib.load(str(SCALER_PATH))
    logger.info("GRU model loaded.")
    return model, scaler


# ─── Inference ──────────────────────────────────────────────────────────────

def predict_gru(model, scaler, df) -> float:
    if model is None or scaler is None:
        logger.warning("GRU model not available, returning default probability 0.5")
        return 0.5

    from services.data_fetcher import prepare_lstm_sequence
    seq = prepare_lstm_sequence(df, scaler=scaler)
    prob = float(model.predict(seq, verbose=0)[0][0])
    return round(prob, 4)


# ─── CLI entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
    train_gru_model()
    print("GRU training complete.")
