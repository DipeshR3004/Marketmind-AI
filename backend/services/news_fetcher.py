"""
services/news_fetcher.py — NewsAPI wrapper for fetching stock-related news.

Returns full article content (not just headlines) for FinBERT sentiment analysis.
"""

import logging
from newsapi import NewsApiClient
from config import settings

logger = logging.getLogger(__name__)

# NSE company name map for better news queries
COMPANY_NAMES: dict[str, str] = {
    "RELIANCE": "Reliance Industries",
    "TCS": "Tata Consultancy Services",
    "HDFCBANK": "HDFC Bank",
    "INFY": "Infosys",
    "ICICIBANK": "ICICI Bank",
    "BHARTIARTL": "Bharti Airtel",
    "HINDUNILVR": "Hindustan Unilever",
    "ITC": "ITC Limited",
    "KOTAKBANK": "Kotak Mahindra Bank",
    "BAJFINANCE": "Bajaj Finance",
    "SBIN": "State Bank of India SBI",
    "WIPRO": "Wipro",
    "ASIANPAINT": "Asian Paints",
    "MARUTI": "Maruti Suzuki",
    "TATAMOTORS": "Tata Motors",
    "SUNPHARMA": "Sun Pharmaceutical",
    "ADANIENT": "Adani Enterprises",
    "NTPC": "NTPC Limited",
    "ONGC": "ONGC Oil India",
    "DRREDDY": "Dr Reddy's Laboratories",
}


def _client() -> NewsApiClient:
    """Return a fresh NewsApiClient (stateless utility)."""
    return NewsApiClient(api_key=settings.NEWS_API_KEY)


def get_company_name(symbol: str) -> str:
    """Resolve NSE symbol to human-readable company name for query building."""
    sym = symbol.upper().replace(".NS", "").replace(".BO", "")
    return COMPANY_NAMES.get(sym, sym)


def fetch_stock_news(symbol: str, n: int = 5) -> list[dict]:
    """
    Fetch the top `n` English news articles related to the given NSE stock.

    Args:
        symbol: NSE ticker (e.g., "RELIANCE").
        n:      Maximum number of articles to return (default 5).

    Returns:
        List of article dicts with keys:
            title, description, content, url, publishedAt, source.
    """
    company = get_company_name(symbol)
    query = f"{company} NSE stock India"

    try:
        api = _client()
        response = api.get_everything(
            q=query,
            language="en",
            sort_by="publishedAt",
            page_size=n,
            page=1,
        )

        articles = response.get("articles", [])
        results = []

        for art in articles[:n]:
            content = art.get("content") or art.get("description") or art.get("title") or ""
            # Strip "[+N chars]" truncation marker from NewsAPI free tier
            if "[+" in content:
                content = content.split("[+")[0].strip()

            results.append({
                "title": art.get("title", ""),
                "description": art.get("description", ""),
                "content": content,
                "url": art.get("url", ""),
                "published_at": art.get("publishedAt", ""),
                "source": art.get("source", {}).get("name", "Unknown"),
            })

        logger.info(f"Fetched {len(results)} articles for {symbol}")
        return results

    except Exception as exc:
        logger.error(f"NewsAPI error for {symbol}: {exc}")
        return []
