"""
services/risk_engine.py — 10-component risk scoring for NSE stocks.

Produces a risk score from 1 (lowest) to 10 (extreme) along with
a label (LOW / MEDIUM / HIGH / EXTREME) and per-component breakdown.
"""

import logging
import numpy as np
import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

# ─── Component weights (must sum to 1.0) ────────────────────────────────────
WEIGHTS = {
    "historical_volatility": 0.15,
    "beta_vs_nifty": 0.12,
    "rsi_extreme": 0.10,
    "momentum": 0.10,
    "volume_consistency": 0.08,
    "bollinger_width": 0.08,
    "price_vs_sma200": 0.12,
    "max_drawdown": 0.10,
    "macd_divergence": 0.07,
    "adx_strength": 0.08,
}


def _clamp(value: float, low: float = 0.0, high: float = 10.0) -> float:
    return max(low, min(high, value))


def compute_risk_score(df: pd.DataFrame) -> dict:
    """
    Compute a 1–10 risk score from 10 technical risk components.

    Args:
        df: Indicator DataFrame from data_fetcher.fetch_stock_history().

    Returns:
        dict with keys:
            risk_score (float), risk_label (str), breakdown (list of dicts).
    """
    close = df["close"]
    volume = df["volume"]
    components = {}

    # ── 1. Historical Volatility (annualised) ────────────────────────────
    returns = close.pct_change().dropna()
    ann_vol = returns.std() * np.sqrt(252)
    # 0%–20% vol → 1, 40%+ → 10
    components["historical_volatility"] = _clamp((ann_vol / 0.04))

    # ── 2. Beta vs Nifty 50 ─────────────────────────────────────────────
    try:
        nifty = yf.download("^NSEI", period="1y", progress=False)["Close"].pct_change().dropna()
        stock_ret = close.pct_change().dropna()
        common = stock_ret.index.intersection(nifty.index)
        if len(common) > 30:
            cov = np.cov(stock_ret.loc[common], nifty.loc[common])
            beta = cov[0, 1] / cov[1, 1]
            # beta 0–0.5 → 1, 2+ → 10
            components["beta_vs_nifty"] = _clamp(beta * 5)
        else:
            components["beta_vs_nifty"] = 5.0
    except Exception:
        components["beta_vs_nifty"] = 5.0

    # ── 3. RSI Extreme ──────────────────────────────────────────────────
    rsi = df["rsi14"].iloc[-1] if "rsi14" in df.columns else 50.0
    if rsi >= 80 or rsi <= 20:
        rsi_score = 9.0
    elif rsi >= 70 or rsi <= 30:
        rsi_score = 6.0
    else:
        rsi_score = 2.0
    components["rsi_extreme"] = rsi_score

    # ── 4. Momentum (20-day ROC) ─────────────────────────────────────────
    if len(close) >= 21:
        roc = (close.iloc[-1] - close.iloc[-21]) / close.iloc[-21] * 100
        # Negative momentum → higher risk
        if roc < -10:
            mom_score = 9.0
        elif roc < -5:
            mom_score = 7.0
        elif roc < 0:
            mom_score = 5.0
        else:
            mom_score = max(1.0, 5.0 - roc / 5)
    else:
        mom_score = 5.0
    components["momentum"] = mom_score

    # ── 5. Volume Consistency ────────────────────────────────────────────
    vol_cv = volume.tail(30).std() / (volume.tail(30).mean() + 1e-9)
    components["volume_consistency"] = _clamp(vol_cv * 5)

    # ── 6. Bollinger Band Width ──────────────────────────────────────────
    if "bb_upper" in df.columns and "bb_lower" in df.columns and "bb_middle" in df.columns:
        bb_width = (df["bb_upper"].iloc[-1] - df["bb_lower"].iloc[-1]) / (df["bb_middle"].iloc[-1] + 1e-9)
        components["bollinger_width"] = _clamp(bb_width * 20)
    else:
        components["bollinger_width"] = 5.0

    # ── 7. Price vs SMA200 ──────────────────────────────────────────────
    if "sma200" in df.columns:
        sma200 = df["sma200"].iloc[-1]
        pct_below = (sma200 - close.iloc[-1]) / (sma200 + 1e-9) * 100
        if pct_below > 15:
            sma_score = 9.0
        elif pct_below > 5:
            sma_score = 6.0
        elif pct_below > 0:
            sma_score = 4.0
        else:
            sma_score = 2.0
        components["price_vs_sma200"] = sma_score
    else:
        components["price_vs_sma200"] = 5.0

    # ── 8. Max Drawdown (52-week) ────────────────────────────────────────
    tail = close.tail(252)
    rolling_max = tail.cummax()
    drawdown = ((tail - rolling_max) / rolling_max).min() * 100  # negative
    dd_abs = abs(float(drawdown))
    components["max_drawdown"] = _clamp(dd_abs / 5)

    # ── 9. MACD Divergence ───────────────────────────────────────────────
    if "macd" in df.columns and "macd_signal" in df.columns:
        macd_diff = abs(df["macd"].iloc[-1] - df["macd_signal"].iloc[-1])
        norm_price = close.iloc[-1] or 1
        components["macd_divergence"] = _clamp(macd_diff / norm_price * 2000)
    else:
        components["macd_divergence"] = 5.0

    # ── 10. ADX Strength (low ADX → choppy → risky) ─────────────────────
    if "adx" in df.columns:
        adx = df["adx"].iloc[-1]
        # ADX < 20 = no trend = risky, ADX > 40 = strong trend = safer
        adx_score = _clamp(max(1, 10 - adx / 5))
        components["adx_strength"] = adx_score
    else:
        components["adx_strength"] = 5.0

    # ── Weighted aggregate ───────────────────────────────────────────────
    final_score = sum(components[k] * WEIGHTS[k] for k in components)
    final_score = round(_clamp(final_score, 1.0, 10.0), 2)

    # ── Label ────────────────────────────────────────────────────────────
    if final_score <= 3:
        label = "LOW"
    elif final_score <= 6:
        label = "MEDIUM"
    elif final_score <= 8:
        label = "HIGH"
    else:
        label = "EXTREME"

    # ── Breakdown for API response ────────────────────────────────────────
    breakdown = []
    desc_map = {
        "historical_volatility": f"Annualised volatility: {ann_vol:.1%}",
        "beta_vs_nifty": "Beta relative to Nifty 50",
        "rsi_extreme": f"RSI: {rsi:.1f} — {'Overbought' if rsi > 65 else 'Oversold' if rsi < 35 else 'Normal range'}",
        "momentum": f"20-day price ROC",
        "volume_consistency": "Volume variability (CV)",
        "bollinger_width": "Bollinger Band width (volatility proxy)",
        "price_vs_sma200": "Price position relative to 200-day SMA",
        "max_drawdown": f"52-week max drawdown: {dd_abs:.1f}%",
        "macd_divergence": "MACD vs Signal divergence",
        "adx_strength": "ADX trend strength (low = choppy)",
    }
    for comp, score in components.items():
        breakdown.append({
            "component": comp.replace("_", " ").title(),
            "score": round(float(score), 2),
            "description": desc_map.get(comp, ""),
        })

    return {
        "risk_score": final_score,
        "risk_label": label,
        "breakdown": breakdown,
    }
