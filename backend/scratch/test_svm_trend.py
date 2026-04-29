import sys
import os
import logging

# Add backend to path so we can import services/models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.trend_engine import trend_engine

logging.basicConfig(level=logging.INFO)

def test_svm():
    symbol = "RELIANCE"
    print(f"--- Testing SVM Trend Classifier for {symbol} ---")
    
    # This will trigger training if model doesn't exist
    result = trend_engine.get_trend_regime(symbol)
    
    print("\nResult:")
    for k, v in result.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    test_svm()
