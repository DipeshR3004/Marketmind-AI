"""
services/data_fetcher.py — yfinance wrapper + technical indicator computation.

All Indian NSE stocks are fetched with the `.NS` suffix.
Technical indicators are computed using the `ta` library.
"""

import logging
from typing import Optional
import numpy as np
import pandas as pd
import yfinance as yf
import requests
from config import settings
import ta
from functools import lru_cache
import time

logger = logging.getLogger(__name__)

# Simple Cache Wrapper for Data Persistence (TTL 5 minutes)
_quote_cache = {}
_history_cache = {}
CACHE_TTL_SECONDS = 300 # 5 Minutes

# ─── Custom Session ─────────────────────────────────────────────────────────
def get_yf_session() -> requests.Session:
    """Create a requests session with a browser user-agent to bypass Yahoo Finance rate limits."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

# ─── Constants ───────────────────────────────────────────────────────────────
LOOKBACK_SEQUENCE = 60    # days — LSTM/GRU sequence length
MIN_TRAINING_ROWS = 100   # minimum rows required after indicator warmup


def _ns(symbol: str) -> str:
    """Append .NS suffix for NSE if not already present."""
    s = symbol.upper().strip()
    if s.startswith("^"): return s # Yahoo Finance indices
    if s in ["NSE", "NIFTY", "SENSEX", "BSX"]: return s # Special indices
    if not s.endswith(".NS") and not s.endswith(".BO"):
        return f"{s}.NS"
    return s


def _get_demo_price(symbol: str) -> float:
    """Deterministic seed for demo prices based on symbol hash, with realistic hardcoded values."""
    realistic_prices = {
        "RELIANCE": 1362.10, "TCS": 3982.10, "HDFCBANK": 799.90, "INFY": 1268.60,
        "ICICIBANK": 1367.60, "SBIN": 1103.30, "TATAMOTORS": 992.80, "ZOMATO": 164.25,
        "ITC": 305.50, "BHARTIARTL": 1841.20, "LT": 4021.10, "BAJFINANCE": 934.75,
        "HINDUNILVR": 2368.80, "AXISBANK": 1050.00, "KOTAKBANK": 1780.00, "SUNPHARMA": 1600.00,
        "M&M": 3053.10, "MARUTI": 13337.00, "HCLTECH": 1285.30, "ASIANPAINT": 2562.90,
        "TITAN": 3600.00, "TATASTEEL": 213.03, "NTPC": 350.00, "ADANIENT": 3100.00,
        "ADANIPORTS": 1350.00, "POWERGRID": 280.00, "ULTRACEMCO": 9700.00, "BAJAJFINSV": 1600.00,
        "ONGC": 283.65, "WIPRO": 204.00, "COALINDIA": 450.00, "INDUSINDBK": 1500.00,
        "GRASIM": 2200.00, "HINDALCO": 1039.90, "NESTLEIND": 2500.00, "TECHM": 1462.60,
        "JSWSTEEL": 850.00, "BAJAJ-AUTO": 9000.00, "DRREDDY": 6100.00, "CIPLA": 1400.00,
        "EICHERMOT": 3800.00, "APOLLOHOSP": 6200.00, "TATACHEM": 1100.00, "TATACONSUM": 1150.00,
        "HEROMOTOCO": 4500.00, "DIVISLAB": 3800.00, "BPCL": 600.00, "UPL": 500.00,
        "BRITANNIA": 4900.00, "SHREECEM": 25500.00, "HDFCLIFE": 600.00, "SBILIFE": 1450.00,
        "PNB": 135.00, "BANKBARODA": 270.00, "IDFCFIRSTB": 85.00, "AUBANK": 600.00,
        "BANDHANBNK": 185.00, "FEDERALBNK": 165.00, "INDIGO": 4640.90, "YESBANK": 19.86,
        "^NSEI": 24173.05, "^NSEBANK": 55979.80, "^CNXIT": 28680.45, "^CNXPHARMA": 20450.00,
        "^INDIAVIX": 19.31, "NTPC": 405.40
    }
    sym = symbol.upper().replace(".NS", "").replace(".BO", "")
    if sym in realistic_prices:
        return realistic_prices[sym]
        
    import hashlib
    h = int(hashlib.md5(symbol.encode()).hexdigest(), 16)
    return float((h % 1500) + 100) # Price between 100 and 1600


# ─── Live Quote ─────────────────────────────────────────────────────────────

def _get_demo_quote(symbol: str) -> dict:
    price = _get_demo_price(symbol)
    return {
        "symbol": symbol.upper(),
        "name": f"{symbol.upper()} (Demo Corporation)",
        "current_price": price,
        "open": price * 0.99,
        "high": price * 1.02,
        "low": price * 0.98,
        "close": price * 0.995,
        "volume": 1200000,
        "week_52_high": price * 1.3,
        "week_52_low": price * 0.7,
        "market_cap": 500000000000,
        "pe_ratio": 22.5,
        "change": round(price * 0.005, 2),
        "change_pct": 0.005,
    }

def fetch_live_quote(symbol: str) -> dict:
    """
    Fetch real-time (or latest) quote for a single NSE stock.
    Robust fallback: uses ticker.history(1d) if info is empty.
    """
    symbol = symbol.upper().strip()
    cache_key = symbol
    now = time.time()
    
    if cache_key in _quote_cache:
        cached_data, timestamp = _quote_cache[cache_key]
        if now - timestamp < CACHE_TTL_SECONDS:
            logger.info(f"Using CACHED quote for {symbol}")
            return cached_data

    if settings.DEMO_MODE:
        logger.info(f"DEMO MODE: Returning mock quote for {symbol}")
        res = _get_demo_quote(symbol)
        _quote_cache[cache_key] = (res, now)
        return res
    symbol_ns = _ns(symbol)
    ticker = yf.Ticker(symbol_ns, session=get_yf_session())
    
    try:
        # 1. Try info dict (fastest)
        info = { }
        try:
            info = ticker.info
        except Exception as e:
            logger.warning(f"ticker.info raised exception for {symbol_ns}: {e}")

        price = info.get("currentPrice") or info.get("regularMarketPrice")
        
        # 2. Fallback to history if info fails or returns 0 (which happens for some tickers/times)
        if price is None or price == 0:
            logger.warning(f"yfinance info unavailable for {symbol_ns}. Falling back to history...")
            hist = ticker.history(period="5d") # Get a few days to compute change
            if hist.empty:
                raise ValueError(f"No market data returned for {symbol_ns}")
            
            # In history(), columns can be MultiIndex (Ticker, Metric) or just Metric
            if isinstance(hist.columns, pd.MultiIndex):
                hist.columns = hist.columns.get_level_values(0)
                
            latest = hist.iloc[-1]
            prev = hist.iloc[-2] if len(hist) > 1 else latest
            
            price = latest["Close"]
            prev_close = prev["Close"]
            open_p = latest["Open"]
            high_p = latest["High"]
            low_p = latest["Low"]
            volume = int(latest["Volume"])
            
            w52_h = info.get("fiftyTwoWeekHigh", price)
            w52_l = info.get("fiftyTwoWeekLow", price)
            m_cap = info.get("marketCap")
            pe = info.get("trailingPE")
            long_name = info.get("longName") or info.get("shortName") or symbol.upper()
        else:
            prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose") or price
            open_p = info.get("open") or info.get("regularMarketOpen") or price
            high_p = info.get("dayHigh") or info.get("regularMarketDayHigh") or price
            low_p = info.get("dayLow") or info.get("regularMarketDayLow") or price
            volume = int(info.get("volume") or info.get("regularMarketVolume") or 0)
            w52_h = info.get("fiftyTwoWeekHigh") or price
            w52_l = info.get("fiftyTwoWeekLow") or price
            m_cap = info.get("marketCap")
            pe = info.get("trailingPE")
            long_name = info.get("longName") or info.get("shortName") or symbol.upper()

        change = price - prev_close
        change_pct = (change / prev_close) if prev_close else 0

        res = {
            "symbol": symbol.upper(),
            "name": long_name,
            "current_price": round(float(price), 2),
            "open": round(float(open_p), 2),
            "high": round(float(high_p), 2),
            "low": round(float(low_p), 2),
            "close": round(float(prev_close), 2),
            "volume": volume,
            "week_52_high": round(float(w52_h), 2),
            "week_52_low": round(float(w52_l), 2),
            "market_cap": m_cap,
            "pe_ratio": pe,
            "change": round(float(change), 2),
            "change_pct": round(float(change_pct), 4),
        }
        _quote_cache[cache_key] = (res, now)
        return res
    except Exception as e:
        logger.error(f"yfinance failed for {symbol}: {e}. Falling back to demo data.")
        res = _get_demo_quote(symbol)
        _quote_cache[cache_key] = (res, now)
        return res


# ─── Historical OHLCV ───────────────────────────────────────────────────────

def _get_demo_history(symbol: str, periods: int = 500, add_indicators: bool = True) -> pd.DataFrame:
    base_price = _get_demo_price(symbol)
    dates = pd.date_range(end=pd.Timestamp.now(), periods=periods, freq='B')
    
    # ─── Unique Seed per Symbol ─────────────────────────────────────────────
    import hashlib
    seed = int(hashlib.md5(symbol.encode()).hexdigest(), 16) % (2**32)
    np.random.seed(seed)
    
    # Generate unique random walk
    # Drift between -0.001 (bearish) and +0.001 (bullish) based on seed
    drift = ((seed % 200) - 100) / 100000.0 
    volatility = 0.01 + (seed % 100) / 5000.0 # Variation in volatility per stock
    returns = np.random.normal(drift, volatility, size=len(dates))
    price_path = base_price * np.exp(np.cumsum(returns))
    
    # Generate realistic candle OHLC relative to the price path
    # Open should be close of previous day (approximately)
    # High/Low should surround them
    df = pd.DataFrame(index=dates)
    df["close"] = price_path
    df["open"] = df["close"].shift(1).fillna(df["close"] * 0.998)
    
    # Randomly vary open slightly so it's not always exactly prev close (gaps)
    df["open"] = df["open"] * (1 + np.random.normal(0, 0.002, size=len(dates)))
    
    df["high"] = df[["open", "close"]].max(axis=1) * (1 + np.random.exponential(0.003, size=len(dates)))
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - np.random.exponential(0.003, size=len(dates)))
    df["volume"] = np.random.randint(100000, 5000000, size=len(dates))
    
    if add_indicators:
        df = _add_indicators(df)
    # Don't drop everything for SMA200 NaNs
    return df.dropna(subset=["close"])

def fetch_stock_history(symbol: str, period: str = "3y", add_indicators: bool = True) -> pd.DataFrame:
    """
    Fetch OHLCV history from yfinance and compute all technical indicators.
    """
    symbol = symbol.upper().strip()
    cache_key = f"{symbol}_{period}_{add_indicators}"
    now = time.time()

    if cache_key in _history_cache:
        cached_df, timestamp = _history_cache[cache_key]
        if now - timestamp < CACHE_TTL_SECONDS:
            logger.info(f"Using CACHED history for {symbol} ({period})")
            return cached_df.copy()

    if settings.DEMO_MODE:
        logger.info(f"DEMO MODE: Generating mock history for {symbol}")
        p_map = {"1mo": 22, "2mo": 44, "3mo": 66, "6mo": 132, "1y": 252, "3y": 750, "5y": 1250}
        days = p_map.get(period, 500)
        df = _get_demo_history(symbol, periods=days, add_indicators=add_indicators)
        _history_cache[cache_key] = (df, now)
        return df

    symbol_ns = _ns(symbol)
    try:
        df: pd.DataFrame = yf.download(symbol_ns, period=period, progress=False, session=get_yf_session())

        if df is None or df.empty:
            raise ValueError(f"No data returned for {symbol}")

        df = df.copy()
        
        # Handle yfinance 0.2.x MultiIndex (Price, Symbol)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        # Flatten names and lowercase
        df.columns = [str(c).lower().strip() for c in df.columns]

        # Map adjusted close
        if "adj close" in df.columns:
            df = df.rename(columns={"adj close": "adj_close"})
        elif "adj_close" not in df.columns and "close" in df.columns:
            df["adj_close"] = df["close"]

        if "close" not in df.columns:
            # Emergency backup for different yfinance versions
            possible_closes = [c for c in df.columns if "close" in c]
            if possible_closes:
                df = df.rename(columns={possible_closes[0]: "close"})
                df["adj_close"] = df["close"]
            else:
                raise ValueError(f"Close column missing among {df.columns}")

        df = _add_indicators(df)
        # Only drop rows where essential indicators like EMA20 are missing.
        # Don't drop everything just because SMA200 is missing for short periods.
        if "ema20" in df.columns:
            df = df.dropna(subset=["ema20"])
        _history_cache[cache_key] = (df, now)
        return df
    except Exception as e:
        logger.error(f"yfinance failed for {symbol} history: {e}. Falling back to demo history.")
        df = _get_demo_history(symbol)
        _history_cache[cache_key] = (df, now)
        return df


def _add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute all required technical indicators."""
    # Ensure float for ta
    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    volume = df["volume"].astype(float)

    # RSI
    rsi = ta.momentum.RSIIndicator(close=close, window=14)
    df["rsi14"] = rsi.rsi()

    # MACD
    macd_ind = ta.trend.MACD(close=close, window_slow=26, window_fast=12, window_sign=9)
    df["macd"] = macd_ind.macd()
    df["macd_signal"] = macd_ind.macd_signal()
    df["macd_diff"] = macd_ind.macd_diff()

    # Bollinger Bands
    bb = ta.volatility.BollingerBands(close=close, window=20, window_dev=2)
    df["bb_upper"] = bb.bollinger_hband()
    df["bb_lower"] = bb.bollinger_lband()
    df["bb_middle"] = bb.bollinger_mavg()
    df["bb_pct"] = bb.bollinger_pband()

    # EMAs / SMAs
    df["ema20"] = ta.trend.EMAIndicator(close=close, window=20).ema_indicator()
    df["ema50"] = ta.trend.EMAIndicator(close=close, window=50).ema_indicator()
    df["sma200"] = ta.trend.SMAIndicator(close=close, window=200).sma_indicator()

    # Volume Change %
    df["volume_change_pct"] = volume.pct_change(periods=1) * 100

    # ATR (Average True Range)
    atr = ta.volatility.AverageTrueRange(high=high, low=low, close=close, window=14)
    df["atr"] = atr.average_true_range()

    # ADX (Average Directional Index)
    adx = ta.trend.ADXIndicator(high=high, low=low, close=close, window=14)
    df["adx"] = adx.adx()

    return df


# ─── Feature Extraction ─────────────────────────────────────────────────────

XGBOOST_FEATURES = [
    "rsi14", "macd", "macd_signal", "bb_upper", "bb_lower",
    "ema20", "ema50", "sma200", "volume_change_pct",
    "fii_net", "sentiment",
]

def extract_xgboost_features(df: pd.DataFrame, fii_net: float = 0.0, sentiment: float = 0.0) -> np.ndarray:
    latest = df.iloc[-1]
    vals = [
        float(latest.get("rsi14", 50.0)),
        float(latest.get("macd", 0.0)),
        float(latest.get("macd_signal", 0.0)),
        float(latest.get("bb_upper", latest["close"])),
        float(latest.get("bb_lower", latest["close"])),
        float(latest.get("ema20", latest["close"])),
        float(latest.get("ema50", latest["close"])),
        float(latest.get("sma200", latest["close"])),
        float(latest.get("volume_change_pct", 0.0)),
        float(fii_net or 0.0),
        float(sentiment or 0.0),
    ]
    return np.array(vals, dtype=np.float32)


SEQUENCE_FEATURES = [
    "open", "high", "low", "close", "volume",
    "rsi14", "macd", "macd_signal",
    "bb_upper", "bb_lower", "bb_middle",
    "ema20", "ema50", "sma200",
    "volume_change_pct",
]

def prepare_lstm_sequence(df: pd.DataFrame, scaler=None):
    cols = [c for c in SEQUENCE_FEATURES if c in df.columns]
    seq = df[cols].tail(LOOKBACK_SEQUENCE).values.astype(np.float32)
    if scaler is not None:
        seq = scaler.transform(seq)
    return seq.reshape(1, LOOKBACK_SEQUENCE, len(cols))


def build_labels(df: pd.DataFrame, forward_days: int = 10, threshold: float = 0.02) -> pd.Series:
    future_close = df["close"].shift(-forward_days)
    label = ((future_close - df["close"]) / df["close"] > threshold).astype(int)
    return label
