"""
routes/sentiment.py — GET /sentiment/{symbol}

Runs FinBERT on top 5 NewsAPI articles for the given NSE stock symbol.
Returns overall sentiment score, label, key event, and per-article breakdown.
"""

import logging
from fastapi import APIRouter, HTTPException, Request

from services.news_fetcher import fetch_stock_news
from services.sentiment_engine import analyze_sentiment
from database.schemas import SentimentResult

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sentiment", tags=["Sentiment"])


@router.get("/{symbol}", response_model=SentimentResult)
async def get_sentiment(symbol: str, request: Request) -> SentimentResult:
    """
    Fetch top 5 news articles for the symbol and run FinBERT sentiment analysis.

    Args:
        symbol: NSE ticker (e.g., RELIANCE, SBIN).

    Returns:
        SentimentResult with overall_score, label, key_event, and breakdown.

    Raises:
        400: Symbol too short.
        503: News fetch or FinBERT inference failure.
    """
    symbol = symbol.upper().strip()
    if len(symbol) < 2:
        raise HTTPException(status_code=400, detail="Invalid symbol.")

    try:
        articles = fetch_stock_news(symbol, n=5)
    except Exception as exc:
        logger.error(f"News fetch failed for {symbol}: {exc}")
        raise HTTPException(status_code=503, detail=f"News API error: {exc}")

    try:
        tokenizer = request.app.state.finbert_tokenizer
        model = request.app.state.finbert_model
        result = analyze_sentiment(articles, tokenizer, model)
    except Exception as exc:
        logger.error(f"FinBERT inference failed for {symbol}: {exc}")
        raise HTTPException(status_code=503, detail=f"Sentiment analysis error: {exc}")

    return SentimentResult(
        symbol=symbol,
        overall_score=result["overall_score"],
        label=result["label"],
        key_event=result["key_event"],
        articles_analyzed=result["articles_analyzed"],
        breakdown=result["breakdown"],
    )
