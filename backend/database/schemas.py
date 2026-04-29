"""
database/schemas.py — Pydantic v2 models for all MongoDB collections.
Used for validation on insert / serialisation on read.
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field
from bson import ObjectId


# ─── ObjectId compatibility helper ──────────────────────────────────────────

class PyObjectId(ObjectId):
    """Allow Pydantic v2 to use BSON ObjectId as a field type."""

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError(f"Invalid ObjectId: {v}")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_plain_validator_function(cls.validate)


# ─── User ────────────────────────────────────────────────────────────────────

class UserSchema(BaseModel):
    """Collection: users"""
    id: Optional[str] = Field(default=None, alias="_id")
    email: str
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}


class UserCreate(BaseModel):
    email: str
    password: str


# ─── Watchlist ───────────────────────────────────────────────────────────────

class WatchlistItem(BaseModel):
    """Collection: watchlist"""
    id: Optional[str] = Field(default=None, alias="_id")
    user_id: str
    symbol: str
    added_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}


# ─── Predictions Cache ───────────────────────────────────────────────────────

class PredictionCache(BaseModel):
    """
    Collection: predictions_cache
    TTL index on created_at expires documents after 24 hours.
    """
    id: Optional[str] = Field(default=None, alias="_id")
    symbol: str
    prediction_json: dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}


# ─── Chat History ────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    """Collection: chat_history"""
    id: Optional[str] = Field(default=None, alias="_id")
    user_id: str = "anonymous"
    role: str   # "user" | "assistant"
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}


# ─── FX Cache ────────────────────────────────────────────────────────────────

class FXCache(BaseModel):
    """Collection: fx_cache — stores previous FX snapshot for delta calculation."""
    id: Optional[str] = Field(default=None, alias="_id")
    rates: dict[str, float]
    fetched_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}


# ─── API Response Shapes ─────────────────────────────────────────────────────

class StockQuote(BaseModel):
    symbol: str
    name: str
    current_price: float
    open: float
    high: float
    low: float
    close: float
    volume: int
    week_52_high: float
    week_52_low: float
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    change: float
    change_pct: float


class SHAPFactor(BaseModel):
    feature: str
    impact: float
    direction: str  # "positive" | "negative"


class PredictionResult(BaseModel):
    symbol: str
    uptrend_probability: float
    downtrend_probability: float
    confidence: str            # HIGH | MEDIUM | LOW
    volatility_range: dict[str, float]
    worst_case: float
    model_breakdown: dict[str, float]
    shap_values: list[SHAPFactor]
    top_factors: list[str]
    summary: str               # NEW: Human-readable unique summary
    recommendation: str        # NEW: BUY | SELL | HOLD | WAIT
    reliability_score: float   # NEW: 0.0-1.0 historical hit rate
    peers: list[dict]          # NEW: List of better/alternative sector peers


class RiskBreakdown(BaseModel):
    component: str
    score: float
    description: str


class RiskResult(BaseModel):
    symbol: str
    risk_score: float
    risk_label: str            # LOW | MEDIUM | HIGH | EXTREME
    breakdown: list[RiskBreakdown]


class SentimentArticle(BaseModel):
    title: str
    sentiment: str
    score: float


class SentimentResult(BaseModel):
    symbol: str
    overall_score: float
    label: str                 # Bullish | Bearish | Neutral
    key_event: str
    articles_analyzed: int
    breakdown: list[SentimentArticle]


class MarketIndex(BaseModel):
    name: str
    symbol: str
    current: float
    change: float
    change_pct: float


class MarketDashboard(BaseModel):
    indices: list[MarketIndex]
    market_mood: str           # Bull | Bear | Sideways | Choppy
    vix: float
    do_not_trade: bool
    mood_reason: str


class SectorResult(BaseModel):
    sector: str
    momentum: float
    signal: str                # STRONG BUY | BUY | WAIT | SELL
    risk: str                  # LOW | MEDIUM | HIGH
    reason: str
    change_pct: float


class FXRate(BaseModel):
    pair: str
    rate: float
    change_pct: float
    impact: str


class FXRates(BaseModel):
    base: str = "INR"
    rates: list[FXRate]
    last_updated: str


class ChatRequest(BaseModel):
    message: str
    history: list[dict[str, str]] = []


class ChatResponse(BaseModel):
    reply: str
    role: str = "assistant"


class SVMTrendResult(BaseModel):
    symbol: str
    trend: str                 # UPTREND | DOWNTREND | NEUTRAL
    trend_value: int           # 1 | 0 | -1
    probability: float
    strength: str              # STRONG | WEAK | UNKNOWN
    adx: float
