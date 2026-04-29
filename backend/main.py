"""
main.py — FastAPI application entry point for MarketMind AI.

Startup:
    - Bypasses blocking imports to ensure the server starts listening on port 8000 immediately.
    - Heavy resources (FinBERT, Ensemble) are loaded in a background task after startup.
"""

import logging
import asyncio
from typing import Any
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.mongodb import connect_to_mongo

# ─── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG_MODE else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
# Silence noisy third-party libraries
logging.getLogger("pymongo").setLevel(logging.WARNING)
logging.getLogger("motor").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("h5py").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


# ─── App Instance ─────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description="Decision Intelligence Platform for Indian retail traders. NSE & BSE only.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── Background Loading ───────────────────────────────────────────────────────

async def load_resources_background():
    """
    Import and load heavy resources in the background.
    This prevents the main thread from hanging during uvicorn import/startup.
    """
    try:
        logger.info("Background resource loading started...")
        
        # Late imports to speed up server start
        from services.sentiment_engine import load_finbert
        from models.ensemble import ensemble
        
        # 1. MongoDB
        await connect_to_mongo()
        logger.info("✓ MongoDB initialized.")
        
        # 2. FinBERT
        tokenizer, model = await asyncio.to_thread(load_finbert)
        app.state.finbert_tokenizer = tokenizer
        app.state.finbert_model = model
        logger.info("✓ FinBERT ready.")
        
        # 3. Ensemble
        await asyncio.to_thread(ensemble.load_all)
        app.state.ensemble = ensemble
        logger.info("✓ Ensemble ready.")
        
        logger.info("ALL SYSTEMS OPERATIONAL (Ready for inference).")
    except Exception as e:
        logger.error(f"Background loading failed: {e}")


@app.on_event("startup")
async def startup_event():
    """Trigger background loading without blocking the event loop."""
    asyncio.create_task(load_resources_background())


# ─── Middleware ────────────────────────────────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log every request path and status code."""
    logger.debug(f"Incoming: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.debug(f"Response: {response.status_code} {request.url.path}")
    return response

# ─── CORS ─────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ──────────────────────────────────────────────────────────────────

# Lazy import routers or just keep them (they are relatively fast if they don't load models)
from routes import stock, predict, sentiment, risk, market, sectors, fx, chat

api_prefix = "/api"
app.include_router(stock.router, prefix=api_prefix)
app.include_router(predict.router, prefix=api_prefix)
app.include_router(sentiment.router, prefix=api_prefix)
app.include_router(risk.router, prefix=api_prefix)
app.include_router(market.router, prefix=api_prefix)
app.include_router(sectors.router, prefix=api_prefix)
app.include_router(fx.router, prefix=api_prefix)
app.include_router(chat.router, prefix=api_prefix)


# ─── Health / Root ────────────────────────────────────────────────────────────

@app.get("/api", tags=["Health"])
async def root() -> dict:
    """Health check endpoint."""
    return {
        "app": settings.APP_NAME,
        "status": "ok",
        "version": "1.0.0",
        "markets": "NSE & BSE (India only)",
    }

@app.get("/api/health", tags=["Health"])
async def health() -> dict:
    """Detailed health check."""
    return {
        "mongodb": "connected" if hasattr(app.state, "ensemble") else "connecting",
        "models": "loaded" if hasattr(app.state, "ensemble") else "loading",
        "debug": settings.DEBUG_MODE,
        "demo_mode": settings.DEMO_MODE,
    }
