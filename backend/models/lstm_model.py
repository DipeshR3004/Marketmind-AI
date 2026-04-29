"""
models/lstm_model.py — CNN-LSTM with Attention for uptrend probability prediction.

Architecture:
    Input (60, n_features)
    → Conv1D(64, kernel=3, relu)
    → MaxPooling1D(2)
    → LSTM(128, return_sequences=True)
    → AttentionLayer
    → LSTM(64)
    → Dense(32, relu)
    → Dense(1, sigmoid)

Train via:  python models/lstm_model.py
Saved to:   models/saved/lstm_model.keras  +  models/saved/lstm_scaler.pkl

Compatible with TensorFlow 2.20+ / Keras 3.
"""

import os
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
    logger.warning("TensorFlow not available (Python 3.14 not supported). LSTM model will return mock predictions.")

from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split

SAVED_DIR = Path(__file__).parent / "saved"
MODEL_PATH = SAVED_DIR / "lstm_model.keras"
SCALER_PATH = SAVED_DIR / "lstm_scaler.pkl"
SEQUENCE_LEN = 60

# Training corpus — 20 major NSE stocks
TRAIN_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "HINDUNILVR", "KOTAKBANK", "AXISBANK", "BHARTIARTL", "ITC",
    "BAJFINANCE", "SBIN", "WIPRO", "SUNPHARMA", "TATAMOTORS",
    "ADANIENT", "NTPC", "ONGC", "MARUTI", "HCLTECH",
]

# Features used — must match SEQUENCE_FEATURES in data_fetcher
N_FEATURES = 15


# ─── Attention Layer ─────────────────────────────────────────────────────────

if HAS_TENSORFLOW:
    class AttentionLayer(keras.layers.Layer):
        """Soft attention over LSTM output sequences — Keras 3 compatible."""

        def __init__(self, **kwargs):
            super().__init__(**kwargs)

        def build(self, input_shape):
            n = int(input_shape[-1])
            self.W = self.add_weight(name="att_W", shape=(n, n), initializer="glorot_uniform", trainable=True)
            self.b = self.add_weight(name="att_b", shape=(n,), initializer="zeros", trainable=True)
            self.V = self.add_weight(name="att_V", shape=(n, 1), initializer="glorot_uniform", trainable=True)
            super().build(input_shape)

        def call(self, inputs):
            score = keras.ops.tanh(keras.ops.tensordot(inputs, self.W, axes=1) + self.b)
            attention_weights = keras.ops.softmax(keras.ops.tensordot(score, self.V, axes=1), axis=1)
            weighted = inputs * attention_weights
            return weighted

        def get_config(self):
            config = super().get_config()
            return config
else:
    # Stub class so imports don't break
    class AttentionLayer:
        pass


# ─── Model Builder ───────────────────────────────────────────────────────────

def build_lstm_model(n_features: int = N_FEATURES):
    if not HAS_TENSORFLOW:
        raise RuntimeError("TensorFlow is not installed. Cannot build LSTM model on Python 3.14.")

    inputs = keras.Input(shape=(SEQUENCE_LEN, n_features), name="lstm_input")
    x = keras.layers.Conv1D(64, kernel_size=3, activation="relu", padding="same", name="conv1d")(inputs)
    x = keras.layers.MaxPooling1D(pool_size=2, name="maxpool")(x)
    x = keras.layers.LSTM(128, return_sequences=True, name="lstm_128")(x)
    x = AttentionLayer(name="attention")(x)
    x = keras.layers.LSTM(64, name="lstm_64")(x)
    x = keras.layers.Dense(32, activation="relu", name="dense_32")(x)
    x = keras.layers.Dropout(0.2)(x)
    outputs = keras.layers.Dense(1, activation="sigmoid", name="output")(x)

    model = keras.Model(inputs=inputs, outputs=outputs, name="cnn_lstm_attention")
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=3e-4),
        loss="binary_crossentropy",
        metrics=["accuracy", keras.metrics.AUC(name="auc")],
    )
    return model


# ─── Training ────────────────────────────────────────────────────────────────

def train_lstm_model() -> None:
    if not HAS_TENSORFLOW:
        raise RuntimeError("TensorFlow is not installed. Cannot train LSTM model on Python 3.14.")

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
        raise RuntimeError("Not enough training data to train LSTM model.")

    X = np.array(X_all, dtype=np.float32)
    y = np.array(y_all, dtype=np.float32)

    scaler = MinMaxScaler()
    X_flat = X.reshape(-1, X.shape[-1])
    X_flat_scaled = scaler.fit_transform(X_flat)
    X = X_flat_scaled.reshape(X.shape)

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.15, shuffle=True, random_state=42)
    model = build_lstm_model(n_features=X.shape[-1])

    callbacks = [
        keras.callbacks.EarlyStopping(monitor="val_auc", patience=5, restore_best_weights=True, mode="max"),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-6),
    ]

    logger.info(f"Training CNN-LSTM on {len(X_train)} sequences …")
    model.fit(X_train, y_train, validation_data=(X_val, y_val), epochs=30, batch_size=64, callbacks=callbacks, verbose=1)
    model.save(str(MODEL_PATH))
    joblib.dump(scaler, str(SCALER_PATH))
    logger.info(f"CNN-LSTM saved to {MODEL_PATH}")


# ─── Load ────────────────────────────────────────────────────────────────────

def load_lstm_model():
    if not HAS_TENSORFLOW:
        logger.warning("TensorFlow not available — LSTM model disabled.")
        return None, None

    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        logger.info("LSTM model not found — training now (this may take a while)…")
        train_lstm_model()

    model = keras.models.load_model(str(MODEL_PATH), custom_objects={"AttentionLayer": AttentionLayer})
    scaler = joblib.load(str(SCALER_PATH))
    logger.info("CNN-LSTM model loaded.")
    return model, scaler


# ─── Inference ──────────────────────────────────────────────────────────────

def predict_lstm(model, scaler, df) -> float:
    if model is None or scaler is None:
        logger.warning("LSTM model not available, returning default probability 0.5")
        return 0.5

    from services.data_fetcher import prepare_lstm_sequence
    seq = prepare_lstm_sequence(df, scaler=scaler)
    prob = float(model.predict(seq, verbose=0)[0][0])
    return round(prob, 4)


# ─── CLI entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
    train_lstm_model()
    print("CNN-LSTM training complete.")
