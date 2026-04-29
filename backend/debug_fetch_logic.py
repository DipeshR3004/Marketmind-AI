import yfinance as yf
import pandas as pd
import numpy as np

def test_fetch_logic():
    symbol = "RELIANCE.NS"
    print(f"--- Testing {symbol} ---")
    
    # Simulate yf.download as in data_fetcher
    df = yf.download(symbol, period="5d", progress=False)
    
    print(f"Columns type: {type(df.columns)}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Replication of my latest logic:
    if isinstance(df.columns, pd.MultiIndex):
        print("Detected MultiIndex. Flattening...")
        df.columns = df.columns.get_level_values(0)
    
    df.columns = [str(c).lower().strip() for c in df.columns]
    print(f"Final columns: {df.columns.tolist()}")
    
    if "close" in df.columns:
        print(f"✓ Close exists. Sample: {df['close'].iloc[-1]}")
    else:
        print("❌ Close MISSING.")
        print(f"Data Head:\n{df.head()}")

if __name__ == "__main__":
    test_fetch_logic()
