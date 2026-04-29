"""
database/mongodb.py — Async MongoDB client using Motor.

Provides connection lifecycle functions and collection accessors.
Configures TTL index on predictions_cache (24-hour expiry).
"""

import logging
import certifi
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING
import asyncio

from config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    """Holds the Motor client and active database reference."""

    client: AsyncIOMotorClient = None  # type: ignore[assignment]
    db: AsyncIOMotorDatabase = None    # type: ignore[assignment]


mongodb = MongoDB()


def get_db() -> AsyncIOMotorDatabase:
    """Return the active async database handle (call after connect_to_mongo)."""
    return mongodb.db


async def connect_to_mongo() -> None:
    """
    Open Motor connection, select the 'marketmind' database,
    and ensure all required indexes are created (asynchronously).
    """
    try:
        # Use the connection string in .env
        # Windows Python 3.13 often requires tlsAllowInvalidCertificates in the URI string.
        # We use connect=False to allow the app to boot even if DB is lagging/handshaking.
        mongodb.client = AsyncIOMotorClient(
            settings.MONGODB_URL, 
            serverSelectionTimeoutMS=5000,
            tlsCAFile=certifi.where(),
            connect=False 
        )
        mongodb.db = mongodb.client["marketmind"]

        # Push index creation to the background so it doesn't block server startup
        asyncio.create_task(create_indexes_background())
        logger.info("MongoDB client initialized (non-blocking).")

    except Exception as e:
        logger.error(f"Failed to initiate MongoDB client: {e}")


async def create_indexes_background():
    """Attempt to create indexes in the background. Does not block startup."""
    try:
        # ── TTL index — predictions expire after 24 h ─────────────────────────
        await mongodb.db["predictions_cache"].create_index(
            [("created_at", ASCENDING)],
            expireAfterSeconds=86400,
            name="predictions_ttl",
        )
        # ── Watchlist compound index ───────────────────────────────────────────
        await mongodb.db["watchlist"].create_index(
            [("user_id", ASCENDING), ("symbol", ASCENDING)],
            unique=True,
            name="watchlist_user_symbol_idx",
        )
        # ── Chat history index ────────────────────────────────────────────────
        await mongodb.db["chat_history"].create_index(
            [("user_id", ASCENDING)],
            name="chat_user_idx",
        )
        # ── FX rates cache index ──────────────────────────────────────────────
        await mongodb.db["fx_cache"].create_index(
            [("fetched_at", ASCENDING)],
            expireAfterSeconds=3600,
            name="fx_cache_ttl",
        )
        logger.info("✓ MongoDB indexes ensured in background.")
    except Exception as e:
        logger.warning(f"Could not ensure MongoDB indexes (will retry on next access): {e}")


async def close_mongo_connection() -> None:
    """Close the Motor client gracefully."""
    if mongodb.client is not None:
        mongodb.client.close()
        logger.info("MongoDB connection closed.")
