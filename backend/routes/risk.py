"""
routes/risk.py — GET /risk/{symbol}

Computes a 10-component risk score (1–10) with label and detailed breakdown
for any NSE stock. Uses the risk_engine service with TA-derived indicators.
"""

import logging
from fastapi import APIRouter, HTTPException, Request

from services.data_fetcher import fetch_stock_history
from services.risk_engine import compute_risk_score
from database.schemas import RiskResult

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/risk", tags=["Risk"])


@router.get("/{symbol}", response_model=RiskResult)
async def get_risk(symbol: str) -> RiskResult:
    """
    Compute multi-dimensional risk score for an NSE stock.

    Components: volatility, beta, RSI extremes, momentum, volume consistency,
    Bollinger band width, SMA200 distance, max drawdown, MACD divergence, ADX.

    Args:
        symbol: NSE ticker (e.g., TATAMOTORS, SUNPHARMA).

    Returns:
        RiskResult with risk_score (1–10), risk_label, and per-component breakdown.

    Raises:
        400: Invalid symbol.
        404: No market data.
        503: Computation error.
    """
    symbol = symbol.upper().strip()
    if len(symbol) < 2:
        raise HTTPException(status_code=400, detail="Invalid symbol.")

    try:
        df = fetch_stock_history(symbol, period="1y")
    except Exception as exc:
        raise HTTPException(status_code=404, detail=f"No data for '{symbol}': {exc}")

    try:
        result = compute_risk_score(df)
    except Exception as exc:
        logger.error(f"Risk computation failed for {symbol}: {exc}")
        raise HTTPException(status_code=503, detail=f"Risk engine error: {exc}")

    return RiskResult(
        symbol=symbol,
        risk_score=result["risk_score"],
        risk_label=result["risk_label"],
        breakdown=result["breakdown"],
    )
