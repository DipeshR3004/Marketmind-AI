"""
routes/sectors.py — GET /sectors

Returns momentum-based ranking of 9 NSE sectors with buy/sell signals.
Sectors: Banking, IT, Pharma, Auto, FMCG, Metals, Energy, Realty, Infrastructure.
"""

import logging
from fastapi import APIRouter, HTTPException

from services.sector_engine import get_sector_rankings
from database.schemas import SectorResult

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sectors", tags=["Sectors"])


@router.get("", response_model=list[SectorResult])
async def get_sectors() -> list[SectorResult]:
    """
    Rank all 9 NSE sectors by 2-month price momentum.

    Each sector is represented by 5 constituent NSE stocks.
    Signal mapping:
        >= +10%  → STRONG BUY  (LOW risk)
        >= +4%   → BUY         (LOW risk)
        >= -2%   → WAIT        (MEDIUM risk)
        >= -8%   → SELL        (HIGH risk)
        < -8%    → SELL        (EXTREME risk)

    Returns:
        List of SectorResult sorted strongest momentum first.

    Raises:
        503: If sector data cannot be fetched.
    """
    try:
        rankings = get_sector_rankings()
        return [SectorResult(**r) for r in rankings]
    except Exception as exc:
        logger.error(f"Sector ranking failed: {exc}")
        raise HTTPException(status_code=503, detail=f"Sector data unavailable: {exc}")
