"""
services/sector_engine.py — Momentum-based sector ranking for the Markets dashboard.
"""

import logging
import numpy as np
from services.data_fetcher import fetch_stock_history

logger = logging.getLogger(__name__)

# Sector → Representative NSE stocks
SECTOR_STOCKS: dict[str, list[str]] = {
    "Banking":        ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS", "AXISBANK.NS"],
    "IT":             ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"],
    "Pharma":         ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "AUROPHARMA.NS"],
    "Auto":           ["TATAMOTORS.NS", "M&M.NS", "MARUTI.NS", "EICHERMOT.NS", "BAJAJ-AUTO.NS"],
    "FMCG":           ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "DABUR.NS"],
    "Metals":         ["TATASTEEL.NS", "JSWSTEEL.NS", "HINDALCO.NS", "VEDL.NS", "COALINDIA.NS"],
    "Energy":         ["RELIANCE.NS", "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "TATAPOWER.NS"],
    "Realty":         ["DLF.NS", "GODREJPROP.NS", "OBEROIRLTY.NS", "PRESTIGE.NS", "BRIGADE.NS"],
    "Infrastructure": ["LT.NS", "ADANIPORTS.NS", "SIEMENS.NS", "ABB.NS", "CUMMINSIND.NS"],
}

def _momentum(symbol: str, period: str = "2mo") -> float:
    """Calculate simple % return over period."""
    try:
        df = fetch_stock_history(symbol, period=period, add_indicators=False)
        if df is None or df.empty or len(df) < 5:
            return 0.0
        closes = df["close"].dropna()
        return float((closes.iloc[-1] - closes.iloc[0]) / closes.iloc[0] * 100)
    except Exception as e:
        logger.error(f"Error computing momentum for {symbol}: {e}")
        return 0.0

def get_sector_rankings() -> list[dict]:
    """Rank sectors based on average momentum of representative stocks."""
    results = []

    for sector, stocks in SECTOR_STOCKS.items():
        momenta = []
        for sym in stocks:
            m = _momentum(sym)
            if m != 0.0: momenta.append(m)
        
        avg_mom = float(np.mean(momenta)) if momenta else 0.0
        
        # Original Logic: Simple Signal mapping
        signal = "WAIT"
        risk = "MEDIUM"
        if avg_mom > 5:
            signal = "STRONG BUY"
            risk = "LOW"
        elif avg_mom > 0:
            signal = "BUY"
            risk = "LOW"
        elif avg_mom < -5:
            signal = "SELL"
            risk = "HIGH"

        results.append({
            "sector": sector,
            "momentum": round(avg_mom, 2),
            "signal": signal,
            "risk": risk,
            "reason": f"Sector {'up' if avg_mom >=0 else 'down'} {abs(avg_mom):.1f}% — {signal.lower()} trend",
            "change_pct": round(avg_mom, 2)
        })

    # Sort strongest → weakest
    results.sort(key=lambda x: x["momentum"], reverse=True)
    return results
