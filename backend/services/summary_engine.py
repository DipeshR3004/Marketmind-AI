"""
services/summary_engine.py — Generates unique AI insights and recommendations for stocks.
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def generate_stock_summary(
    symbol: str, 
    ensemble_res: Dict[str, Any], 
    svm_res: Dict[str, Any], 
    sentiment_score: float,
    latest_metrics: Dict[str, Any]
) -> Dict[str, str]:
    """
    Synthesizes multiple model outputs into a human-readable summary.
    Handles 'Divergence' between current regime and future probability.
    """
    uptrend_prob = ensemble_res.get("uptrend_probability", 0.5)
    confidence = ensemble_res.get("confidence", "MEDIUM")
    trend = svm_res.get("trend", "NEUTRAL")
    adx = svm_res.get("adx", 20)
    
    rsi = latest_metrics.get("rsi14", 50)
    price = latest_metrics.get("close", 0)
    change = latest_metrics.get("change_pct", 0)

    # --- Divergence Detection Logic ---
    is_bull_trap = trend == "UPTREND" and uptrend_prob < 0.45
    is_bear_trap = trend == "DOWNTREND" and uptrend_prob > 0.55

    # 1. Determine Recommendation
    recommendation = "HOLD"
    if is_bull_trap:
        recommendation = "CAUTION / SELL"
    elif is_bear_trap:
        recommendation = "WATCH / ACCUMULATE"
    elif uptrend_prob > 0.70 and trend == "UPTREND":
        recommendation = "BUY"
    elif uptrend_prob < 0.35 and trend == "DOWNTREND":
        recommendation = "SELL"
    elif rsi > 75:
        recommendation = "OVERBOUGHT"
    elif rsi < 25:
        recommendation = "OVERSOLD"

    # 2. Build Unique Summary Parts
    parts = []
    
    # Opening: State the current Regime vs AI Projection
    if trend == "UPTREND":
        parts.append(f"{symbol} is currently in a technical UPTREND at ₹{price:,.2f}.")
    else:
        parts.append(f"{symbol} is locked in a DOWNTREND regime at ₹{price:,.2f}.")

    # Addressing the Divergence (The "Glitch" the user sees)
    if is_bull_trap:
        parts.append(f"CRITICAL DIVERGENCE: Although the price action is presently bullish, our AI ensemble predicts a { (1-uptrend_prob)*100:.0f}% chance of a pullback. This suggests a potential 'Bull Trap' or momentum exhaustion.")
    elif is_bear_trap:
        parts.append(f"REVERSAL ALERT: Despite the current downtrend, the AI has detected an early {uptrend_prob*100:.0f}% probability shift toward the upside. A 'Bear Trap' may be forming.")
    else:
        parts.append(f"The AI projection ({uptrend_prob*100:.0f}% probability) is currently aligned with the {trend} regime.")

    # Technical Context
    if adx > 25:
        parts.append(f"Trend strength is strong (ADX: {adx:.1f}).")
    else:
        parts.append("However, the current move lacks high-conviction strength (ADX < 25).")

    if rsi > 70:
        parts.append("Technical indicators show the stock is reaching overbought territory.")
    elif rsi < 30:
        parts.append("Indicators suggest the stock is reaching oversold territory, attracting value interest.")

    # News & Final Verdict
    if sentiment_score > 0.4:
        parts.append("Highly positive news sentiment is supporting this move.")
    elif sentiment_score < -0.4:
        parts.append("Negative news sentiment is acting as a major headwind.")

    # Final Verdict
    if recommendation == "BUY":
        parts.append("VERDICT: Strong alignment between indicators. Favorable entry point.")
    elif recommendation == "CAUTION / SELL":
        parts.append("VERDICT: High risk of reversal. Recommend tightening stop-losses or taking partial profits.")
    elif recommendation == "WATCH / ACCUMULATE":
        parts.append("VERDICT: Early recovery signs detected. Monitor for breakout confirm.")
    else:
        parts.append("VERDICT: Mixed signals. Patience is advised until the divergence resolves.")

    return {
        "summary": " ".join(parts),
        "recommendation": recommendation
    }
