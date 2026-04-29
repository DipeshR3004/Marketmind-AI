"""
services/sentiment_engine.py — FinBERT-powered financial sentiment analysis.

The FinBERT model (ProsusAI/finbert) must be loaded ONCE at app startup
and passed in as arguments. Do NOT call load_finbert() per request.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)

# ─── Try importing PyTorch (not available on Python 3.14) ────────────────────
try:
    import torch
    import torch.nn.functional as F
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    logger.warning("PyTorch not available (Python 3.14 not supported). Sentiment analysis will return neutral results.")

# FinBERT label mapping
LABEL_MAP = {
    "positive": "Bullish",
    "negative": "Bearish",
    "neutral": "Neutral",
}


def load_finbert() -> tuple[Any, Any]:
    """
    Download and return (tokenizer, model) for ProsusAI/finbert.
    Call this ONCE at FastAPI lifespan startup.

    Returns:
        (AutoTokenizer, AutoModelForSequenceClassification) — both in eval mode.
        Returns (None, None) if PyTorch is not available.
    """
    if not HAS_TORCH:
        logger.warning("PyTorch not installed — FinBERT disabled. Returning None.")
        return None, None

    from transformers import AutoTokenizer, AutoModelForSequenceClassification

    model_name = "ProsusAI/finbert"
    logger.info(f"Loading FinBERT from {model_name} …")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    model.eval()
    logger.info("FinBERT loaded successfully.")
    return tokenizer, model


def _classify_text(text: str, tokenizer: Any, model: Any) -> dict:
    """
    Run a single text through FinBERT and return {label, score, logits}.
    """
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=True,
    )
    with torch.no_grad():
        outputs = model(**inputs)

    probs = F.softmax(outputs.logits, dim=-1).squeeze()
    predicted_idx = torch.argmax(probs).item()
    raw_label = model.config.id2label[predicted_idx]
    score = probs[predicted_idx].item()

    return {
        "raw_label": raw_label,
        "label": LABEL_MAP.get(raw_label, "Neutral"),
        "score": round(float(score), 4),
    }


def analyze_sentiment(
    articles: list[dict],
    tokenizer: Any,
    model: Any,
) -> dict:
    """
    Run FinBERT on a list of news articles and return aggregate sentiment.
    Falls back to neutral results if PyTorch/FinBERT is unavailable.
    """
    if not articles:
        return {
            "overall_score": 0.0,
            "label": "Neutral",
            "key_event": "No recent news found",
            "articles_analyzed": 0,
            "breakdown": [],
        }

    # If FinBERT is not loaded, return neutral
    if tokenizer is None or model is None:
        return {
            "overall_score": 0.0,
            "label": "Neutral",
            "key_event": "Sentiment model unavailable (PyTorch not installed)",
            "articles_analyzed": 0,
            "breakdown": [],
        }

    breakdown = []
    score_sum = 0.0

    for art in articles:
        text = f"{art.get('title', '')} {art.get('content', '')}".strip()
        if not text:
            continue

        result = _classify_text(text[:512], tokenizer, model)

        # Convert to −1 / 0 / +1 dimensional score
        direction = {
            "positive": 1.0,
            "negative": -1.0,
            "neutral": 0.0,
        }.get(result["raw_label"], 0.0)

        weighted = direction * result["score"]
        score_sum += weighted

        breakdown.append({
            "title": art.get("title", "")[:120],
            "sentiment": result["label"],
            "score": result["score"],
        })

    n = len(breakdown) or 1
    overall_score = round(score_sum / n, 4)

    # Map to label
    if overall_score > 0.2:
        label = "Bullish"
    elif overall_score < -0.2:
        label = "Bearish"
    else:
        label = "Neutral"

    # Key event = title of most confident article
    key_event = "No significant event detected"
    if breakdown:
        top = max(breakdown, key=lambda x: x["score"])
        key_event = top["title"] or "No significant event detected"

    return {
        "overall_score": overall_score,
        "label": label,
        "key_event": key_event,
        "articles_analyzed": len(breakdown),
        "breakdown": breakdown,
    }
