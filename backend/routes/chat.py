"""
routes/chat.py — POST /chat

Gemini-powered AI financial assistant for Indian retail traders.
Uses google-generativeai SDK with a strict educational system prompt.
Persists chat history in MongoDB chat_history collection.
"""

import asyncio
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request

import google.generativeai as genai

from config import settings
from database.mongodb import get_db
from database.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chatbot"])

# ─── Configuration ──────────────────────────────────────────────────────────
if not settings.GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY is missing!")
else:
    genai.configure(api_key=settings.GEMINI_API_KEY)

# ─── System instruction ───────────────────────────────────────────────────────
SYSTEM_INSTRUCTION = (
    "You are MarketMind AI's financial assistant for Indian retail traders. "
    "Help beginners understand stocks and market concepts. "
    "Explain in simple English or Hinglish. "
    "Never give direct buy/sell advice as a licensed advisor. "
    "Always end stock-specific responses with: "
    "This is for educational purposes only. Not SEBI registered advice."
)


@router.post("", response_model=ChatResponse)
async def chat(body: ChatRequest) -> ChatResponse:
    """
    Send a user message to Gemini and return the assistant reply.
    """
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API Key not configured on server.")

    try:
        # Dynamic model discovery to find what this specific key supports
        available_models = [
            m.name for m in genai.list_models() 
            if 'generateContent' in m.supported_generation_methods
        ]
        
        # Prefer flash -> pro -> others
        mname = "models/gemini-1.5-flash"
        if mname not in available_models:
            # Fallback to whatever is available
            mname = available_models[0] if available_models else "models/gemini-pro"

        logger.info(f"Using Gemini model: {mname}")
        model_to_use = genai.GenerativeModel(
            model_name=mname,
            system_instruction=SYSTEM_INSTRUCTION,
        )

        # Build conversation history in Gemini format
        history_formatted = []
        for turn in body.history:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            gemini_role = "model" if role == "assistant" else "user"
            history_formatted.append({"role": gemini_role, "parts": [content]})

        chat_session = model_to_use.start_chat(history=history_formatted)
        response = chat_session.send_message(body.message)
        reply = response.text.strip()

    except Exception as exc:
        logger.error(f"Gemini API error: {exc}")
        raise HTTPException(status_code=503, detail=f"AI service unavailable: {exc}")

    # ── Persist to MongoDB (Non-blocking) ────────────────────────────────
    asyncio.create_task(_persist_chat(body.message, reply))

    return ChatResponse(reply=reply, role="assistant")


async def _persist_chat(user_msg: str, assistant_msg: str):
    """Background task to save chat turns."""
    try:
        db = get_db()
        now = datetime.now(timezone.utc)
        await db["chat_history"].insert_many([
            {"user_id": "anonymous", "role": "user", "message": user_msg, "created_at": now},
            {"user_id": "anonymous", "role": "assistant", "message": assistant_msg, "created_at": now},
        ], ordered=False)
    except Exception as exc:
        logger.warning(f"Chat persistence failing in background: {exc}")
