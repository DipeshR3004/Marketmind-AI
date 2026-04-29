"""
models/ensemble.py — Weighted ensemble of CNN-LSTM, GRU, and XGBoost models.

Ensemble weights:
    XGBoost  30%
    LSTM     40%
    GRU      30%

After prediction, SHAP is run on the XGBoost model to produce feature-level
explanations. Returns a fully structured prediction dict (never a price target).
"""

import logging
import numpy as np

logger = logging.getLogger(__name__)

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False

from models.lstm_model import load_lstm_model, predict_lstm, AttentionLayer  # noqa: F401
from models.gru_model import load_gru_model, predict_gru
from models.xgboost_model import load_xgboost_model, predict_xgboost, FEATURE_COLS
from services.data_fetcher import extract_xgboost_features

# Ensemble weights
W_XGBOOST = 0.30
W_LSTM = 0.40
W_GRU = 0.30

FEATURE_LABELS = [
    "RSI(14)", "MACD", "MACD Signal",
    "BB Upper", "BB Lower",
    "EMA 20", "EMA 50", "SMA 200",
    "Volume Change %",
    "FII Net Activity",
    "News Sentiment",
]


class EnsemblePredictor:
    """
    Singleton-style container that holds all three loaded models.
    Instantiated once at FastAPI startup and reused for every request.
    """

    def __init__(self):
        self.lstm_model = None
        self.lstm_scaler = None
        self.gru_model = None
        self.gru_scaler = None
        self.xgb_model = None
        self.xgb_scaler = None
        self._shap_explainer = None

    def load_all(self) -> None:
        """
        Load all three models from disk (or train if missing).
        Call once at application startup.
        """
        try:
            logger.info("Loading CNN-LSTM model …")
            self.lstm_model, self.lstm_scaler = load_lstm_model()
        except Exception as e:
            logger.warning(f"LSTM model could not be loaded: {e}")

        try:
            logger.info("Loading GRU model …")
            self.gru_model, self.gru_scaler = load_gru_model()
        except Exception as e:
            logger.warning(f"GRU model could not be loaded: {e}")

        try:
            logger.info("Loading XGBoost model …")
            self.xgb_model, self.xgb_scaler = load_xgboost_model()
        except Exception as e:
            logger.warning(f"XGBoost model could not be loaded: {e}")

        # Build SHAP TreeExplainer once at startup
        if self.xgb_model is not None and HAS_SHAP:
            try:
                self._shap_explainer = shap.TreeExplainer(self.xgb_model)
            except Exception as e:
                logger.warning(f"SHAP explainer could not be created: {e}")

        logger.info("Ensemble loading complete (some models may be unavailable).")

    def predict(
        self,
        symbol: str,
        df,
        fii_net: float = 0.0,
        sentiment_score: float = 0.0,
    ) -> dict:
        """
        Run the full ensemble prediction pipeline.
        """
        # ── Individual model predictions ─────────────────────────────────
        lstm_prob = predict_lstm(self.lstm_model, self.lstm_scaler, df)
        gru_prob = predict_gru(self.gru_model, self.gru_scaler, df)

        features = extract_xgboost_features(df, fii_net=fii_net, sentiment=sentiment_score)

        if self.xgb_model is not None and self.xgb_scaler is not None:
            xgb_prob = predict_xgboost(self.xgb_model, self.xgb_scaler, features)
        else:
            xgb_prob = 0.5

        # ── Weighted ensemble ────────────────────────────────────────────
        ensemble_prob = round(
            W_XGBOOST * xgb_prob + W_LSTM * lstm_prob + W_GRU * gru_prob, 4
        )
        downtrend_prob = round(1.0 - ensemble_prob, 4)

        # ── Confidence tier ──────────────────────────────────────────────
        spread = max(ensemble_prob, downtrend_prob) - min(ensemble_prob, downtrend_prob)
        if spread >= 0.4:
            confidence = "HIGH"
        elif spread >= 0.2:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

        # ── Volatility range estimate (ATR-based) ────────────────────────
        atr = float(df["atr"].iloc[-1]) if "atr" in df.columns else 0
        close = float(df["close"].iloc[-1])
        atr_pct = (atr / close * 100) if close else 0
        vol_low = round(-atr_pct * 2, 2)
        vol_high = round(atr_pct * 2, 2)
        worst_case = round(vol_low * 1.5, 2)

        # ── SHAP on XGBoost ──────────────────────────────────────────────
        shap_list = []
        top_factors = []

        if self._shap_explainer is not None and self.xgb_scaler is not None:
            try:
                X_scaled = self.xgb_scaler.transform(features.reshape(1, -1))
                shap_vals = self._shap_explainer.shap_values(X_scaled)[0]

                for i, (feat_label, val) in enumerate(zip(FEATURE_LABELS, shap_vals)):
                    shap_list.append({
                        "feature": feat_label,
                        "impact": round(float(val), 4),
                        "direction": "positive" if val >= 0 else "negative",
                    })

                shap_list.sort(key=lambda x: abs(x["impact"]), reverse=True)

                for item in shap_list[:5]:
                    direction_word = "supports uptrend" if item["direction"] == "positive" else "signals downside risk"
                    top_factors.append(f"{item['feature']} {direction_word}")
            except Exception as e:
                logger.warning(f"SHAP analysis failed: {e}")

        return {
            "symbol": symbol.upper(),
            "uptrend_probability": ensemble_prob,
            "downtrend_probability": downtrend_prob,
            "confidence": confidence,
            "volatility_range": {"low": vol_low, "high": vol_high},
            "worst_case": worst_case,
            "model_breakdown": {
                "xgboost": xgb_prob,
                "lstm": lstm_prob,
                "gru": gru_prob,
            },
            "shap_values": shap_list,
            "top_factors": top_factors,
        }


# Module-level singleton — imported and used in routes/predict.py
ensemble = EnsemblePredictor()
