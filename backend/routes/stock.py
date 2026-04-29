"""
routes/stock.py — GET /stock/{symbol}

Returns live price, OHLCV, 52-week range, market cap, and daily change
for any NSE-listed stock using yfinance with .NS suffix.
"""

import logging
from fastapi import APIRouter, HTTPException, Request

from services.data_fetcher import fetch_live_quote, fetch_stock_history
from database.schemas import StockQuote

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/stock", tags=["Stock Data"])


@router.get("/{symbol}/history")
async def get_stock_history(symbol: str, period: str = "6mo"):
    """
    Fetch historical price data for charting.
    """
    symbol = symbol.upper().strip()
    try:
        df = fetch_stock_history(symbol, period=period)
        # Format for Recharts: list of dicts with 'date' and 'price'
        history = []
        for index, row in df.iterrows():
            history.append({
                "date": index.strftime("%Y-%m-%d"),
                "price": round(float(row["close"]), 2),
                "volume": int(row["volume"])
            })
        return history
    except Exception as exc:
        logger.error(f"Error fetching history for {symbol}: {exc}")
        raise HTTPException(status_code=503, detail="Could not fetch price history.")


@router.get("/{symbol}", response_model=StockQuote)
async def get_stock(symbol: str, request: Request) -> StockQuote:
    """
    Fetch live market data for an NSE-listed stock.
    """
    symbol = symbol.upper().strip()
    if len(symbol) < 2:
        raise HTTPException(status_code=400, detail="Symbol must be at least 2 characters.")

    try:
        quote = fetch_live_quote(symbol)
        if quote["current_price"] == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No market data found for symbol '{symbol}'. Verify it is a valid NSE ticker.",
            )
        return StockQuote(**quote)

    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error fetching stock data for {symbol}: {exc}")
        raise HTTPException(
            status_code=503,
            detail=f"Could not retrieve market data for '{symbol}': {str(exc)}",
        )
