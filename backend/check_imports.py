print("Testing backend imports...")
try:
    import logging
    import asyncio
    from fastapi import FastAPI, Request
    print("✓ Basic imports OK")
    
    from config import settings
    print("✓ Config OK")
    
    from database.mongodb import connect_to_mongo
    print("✓ MongoDB module OK")
    
    from services.sentiment_engine import load_finbert
    print("✓ Sentiment Engine OK")
    
    from models.ensemble import ensemble
    print("✓ Ensemble OK")
    
    print("Testing routes...")
    from routes import stock, predict, sentiment, risk, market, sectors, fx, chat
    print("✓ All routes OK")
    
    print("\nALL IMPORTS SUCCESSFUL.")
except Exception as e:
    print(f"\nFATAL IMPORT ERROR: {e}")
    import traceback
    traceback.print_exc()
