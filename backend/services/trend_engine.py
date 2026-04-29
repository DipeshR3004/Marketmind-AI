"""
services/trend_engine.py — Orchestrates SVM-based market regime detection.
"""

import logging
import pandas as pd
from models.svm_trend import load_svm_model, predict_trend
from services.data_fetcher import fetch_stock_history

logger = logging.getLogger(__name__)

class TrendEngine:
    def __init__(self):
        self.model = None
        self.scaler = None

    def _ensure_loaded(self):
        if self.model is None or self.scaler is None:
            self.model, self.scaler = load_svm_model()

    def get_trend_regime(self, symbol: str, df: pd.DataFrame = None) -> dict:
        """
        Get the current market regime for a symbol.
        If df is not provided, it will be fetched.
        """
        try:
            self._ensure_loaded()
            
            if df is None:
                # Need at least 30 days of data for features (20-day slope + 10-day bullish %)
                # We fetch 1y to ensure indicators have enough lookback
                df = fetch_stock_history(symbol, period="1y")
            
            if df.empty or len(df) < 30:
                logger.warning(f"Insufficient data for {symbol} to determine trend.")
                return self._get_empty_result(symbol)
                
            result = predict_trend(self.model, self.scaler, df)
            result["symbol"] = symbol.upper()
            return result
            
        except Exception as e:
            logger.error(f"TrendEngine failed for {symbol}: {e}")
            return self._get_empty_result(symbol)

    def _get_empty_result(self, symbol: str) -> dict:
        return {
            "symbol": symbol.upper(),
            "trend": "NEUTRAL",
            "trend_value": -1,
            "probability": 0.0,
            "strength": "UNKNOWN",
            "adx": 0.0
        }

# Singleton instance
trend_engine = TrendEngine()
