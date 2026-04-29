import yfinance as yf
import requests
import logging

logging.basicConfig(level=logging.INFO)

def _get_yf_session():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

def test_yf():
    symbol = "RELIANCE.NS"
    print(f"Testing {symbol}...")
    session = _get_yf_session()
    ticker = yf.Ticker(symbol, session=session)
    
    try:
        print("Fetching info...")
        info = ticker.info
        print(f"Price: {info.get('currentPrice')}")
    except Exception as e:
        print(f"Info error: {e}")
        
    try:
        print("Fetching history...")
        hist = ticker.history(period="1d")
        print(f"History head:\n{hist}")
    except Exception as e:
        print(f"History error: {e}")

if __name__ == "__main__":
    test_yf()
