import yfinance as yf
import pandas as pd

symbol = "RELIANCE.NS"
print(f"Testing yfinance download for {symbol}...")
df = yf.download(symbol, period="1y", progress=False)

print(f"Dataframe empty: {df.empty}")
if not df.empty:
    print(f"Columns: {df.columns}")
    print(f"Shape: {df.shape}")
    print(df.head())
else:
    print("NO DATA RETURNED.")
    # Check ticker info
    t = yf.Ticker(symbol)
    print("Ticker info exists:", bool(t.info))
    if t.info:
        print("Current Price (info):", t.info.get("currentPrice"))
