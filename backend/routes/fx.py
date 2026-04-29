"""
routes/fx.py — GET /fx/rates

Returns USD/INR, EUR/INR, GBP/INR, JPY/INR, CNY/INR exchange rates
with 1-day change % and FX impact commentary for Indian traders.
"""

import logging
from fastapi import APIRouter, HTTPException, Request

from services.fx_service import fetch_fx_rates
from database.mongodb import get_db
from database.schemas import FXRates

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/fx", tags=["FX Rates"])


@router.get("/rates", response_model=FXRates)
async def get_fx_rates() -> FXRates:
    """
    Fetch current FX rates against INR for USD, EUR, GBP, JPY, CNY.

    Uses ExchangeRate API (free tier) for live rates.
    Compares against the previous MongoDB-cached snapshot to compute
    1-day change % — no paid historical API required.

    Returns:
        FXRates with list of {pair, rate, change_pct, impact}.

    Raises:
        503: If ExchangeRate API call fails.
    """
    try:
        db = get_db()
        data = await fetch_fx_rates(db=db)
        return FXRates(**data)
    except Exception as exc:
        logger.error(f"FX rates fetch failed: {exc}")
        raise HTTPException(status_code=503, detail=f"FX data unavailable: {exc}")
