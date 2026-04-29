"""
services/fx_service.py — ExchangeRate API integration for INR currency pairs.

Uses a MongoDB fx_cache collection to store the previous snapshot and compute
1-day change % without needing a paid historical-data API tier.
"""

import logging
import httpx
from datetime import datetime, timedelta, timezone
from config import settings

logger = logging.getLogger(__name__)

EXCHANGERATE_BASE_URL = "https://v6.exchangerate-api.com/v6/{key}/latest/{base}"

# Currencies of interest vs INR (all fetched relative to USD then converted)
CURRENCY_PAIRS = ["USD", "EUR", "GBP", "JPY", "CNY"]

FX_IMPACT: dict[str, str] = {
    "USD": "Direct import costs & FII flows are USD-denominated",
    "EUR": "EU export competitiveness; pharma/chemical sector impact",
    "GBP": "UK trade & IT services exports; Infosys/Wipro revenue impact",
    "JPY": "JPY weakness signals risk-off; auto sector & yen-carry trades",
    "CNY": "China trade competition; metals & manufacturing cost pressure",
}


async def fetch_fx_rates(db=None) -> dict:
    """
    Fetch latest USD/INR, EUR/INR, GBP/INR, JPY/INR, CNY/INR rates.

    Compares with the previous cached snapshot (stored in MongoDB `fx_cache`)
    to compute 1-day change %.  Falls back to 0.0 % if no prior snapshot.

    Args:
        db: AsyncIOMotorDatabase — used to read/write fx_cache collection.
            If None, 1-day change is reported as 0.0.

    Returns:
        dict matching FXRates schema with `rates` list and `last_updated`.
    """
    url = EXCHANGERATE_BASE_URL.format(key=settings.EXCHANGERATE_API_KEY, base="USD")

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()

    conversion = data.get("conversion_rates", {})
    inr_per_usd = conversion.get("INR", 83.0)

    # Build INR cross rates: X/INR = (INR/USD) / (X/USD)
    rates_now: dict[str, float] = {}
    for ccy in CURRENCY_PAIRS:
        if ccy == "USD":
            rates_now["USD"] = inr_per_usd
        else:
            x_per_usd = conversion.get(ccy, 1.0)
            rates_now[ccy] = round(inr_per_usd / x_per_usd, 4) if x_per_usd else inr_per_usd

    # ── Load previous snapshot from MongoDB ──────────────────────────────
    prev_rates: dict[str, float] = {}
    if db is not None:
        try:
            one_day_ago = datetime.now(timezone.utc) - timedelta(hours=20)
            doc = await db["fx_cache"].find_one(
                {"fetched_at": {"$lt": datetime.now(timezone.utc)},
                 "fetched_at": {"$gt": one_day_ago}},
                sort=[("fetched_at", -1)],
            )
            if doc:
                prev_rates = doc.get("rates", {})
        except Exception as exc:
            logger.warning(f"Could not read previous FX snapshot: {exc}")

        # ── Save current snapshot ─────────────────────────────────────────
        try:
            await db["fx_cache"].insert_one({
                "rates": rates_now,
                "fetched_at": datetime.now(timezone.utc),
            })
        except Exception as exc:
            logger.warning(f"Could not save FX snapshot: {exc}")

    # ── Build response ────────────────────────────────────────────────────
    rates_list = []
    for ccy in CURRENCY_PAIRS:
        current = rates_now.get(ccy, 0)
        previous = prev_rates.get(ccy, current)
        change_pct = ((current - previous) / previous * 100) if previous else 0.0

        rates_list.append({
            "pair": f"{ccy}/INR",
            "rate": round(current, 4),
            "change_pct": round(change_pct, 4),
            "impact": FX_IMPACT.get(ccy, ""),
        })

    return {
        "base": "INR",
        "rates": rates_list,
        "last_updated": data.get("time_last_update_utc", datetime.utcnow().isoformat()),
    }
