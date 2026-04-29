"""
routes/market.py — GET /market/dashboard

Returns live data for Nifty 50, Bank Nifty, Nifty IT, Nifty Pharma,
India VIX, an overall market mood label, and the do_not_trade flag.

do_not_trade = True when India VIX > 20 AND market is Choppy or Bear.
"""

import logging
import yfinance as yf
from fastapi import APIRouter, HTTPException

from database.schemas import MarketDashboard, MarketIndex
from services.data_fetcher import fetch_live_quote, get_yf_session

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/market", tags=["Market"])

# NSE index yfinance tickers
INDEX_MAP = [
    ("Nifty 50",      "^NSEI"),
    ("Bank Nifty",    "^NSEBANK"),
    ("Nifty IT",      "^CNXIT"),
    ("Nifty Pharma",  "^CNXPHARMA"),
]
VIX_TICKER = "^INDIAVIX"


def _fetch_index(name: str, ticker: str) -> dict:
    """Fetch latest price and daily change for a single index."""
    try:
        data = fetch_live_quote(ticker)
        return {
            "name": name,
            "symbol": ticker,
            "current": data["current_price"],
            "change": data["change"],
            "change_pct": data["change_pct"],
        }
    except Exception as exc:
        logger.warning(f"Failed to fetch {ticker}: {exc}")
        return {"name": name, "symbol": ticker, "current": 0, "change": 0, "change_pct": 0}


def _determine_mood(indices: list[dict], vix: float) -> tuple[str, str]:
    """
    Derive market mood from index performance and VIX level.

    Returns:
        (mood_label, mood_reason)
        mood_label ∈ {Bull, Bear, Sideways, Choppy}
    """
    avg_change = sum(i["change_pct"] for i in indices) / max(len(indices), 1)

    if vix > 25:
        return "Choppy", f"India VIX at {vix:.1f} — extreme fear in market"
    if vix > 20:
        if avg_change < 0:
            return "Bear", f"VIX elevated ({vix:.1f}) with negative index movement"
        return "Choppy", f"VIX elevated ({vix:.1f}) — volatility above comfort zone"

    if avg_change > 0.8:
        return "Bull", f"Strong broad-market gains, average +{avg_change:.2f}%"
    if avg_change < -0.8:
        return "Bear", f"Broad-market selling, average {avg_change:.2f}%"
    return "Sideways", f"Market consolidating, average move {avg_change:.2f}%"


@router.get("/dashboard", response_model=MarketDashboard)
async def market_dashboard() -> MarketDashboard:
    """
    Return live Nifty 50, Bank Nifty, Nifty IT, Nifty Pharma data,
    market mood, India VIX, and do_not_trade flag.

    do_not_trade is True when:
        India VIX > 20  AND  market mood is Choppy or Bear.

    Returns:
        MarketDashboard with indices[], market_mood, vix, do_not_trade, mood_reason.

    Raises:
        503: If all index fetches fail.
    """
    try:
        indices_raw = [_fetch_index(name, ticker) for name, ticker in INDEX_MAP]

        # Fetch VIX
        vix = 0.0
        try:
            vix_data = fetch_live_quote(VIX_TICKER)
            vix = float(vix_data.get("current_price") or 0)
        except Exception as exc:
            logger.warning(f"VIX fetch failed: {exc}")

        mood, reason = _determine_mood(indices_raw, vix)
        do_not_trade = vix > 20 and mood in ("Choppy", "Bear")

        return MarketDashboard(
            indices=[MarketIndex(**i) for i in indices_raw],
            market_mood=mood,
            vix=round(vix, 2),
            do_not_trade=do_not_trade,
            mood_reason=reason,
        )

    except Exception as exc:
        logger.error(f"Market dashboard error: {exc}")
        raise HTTPException(status_code=503, detail=f"Market data unavailable: {exc}")
