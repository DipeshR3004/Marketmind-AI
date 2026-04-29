import requests
import sys

API_BASE = "http://localhost:8001/api"

def test_endpoint(endpoint, method="GET", json_body=None):
    url = f"{API_BASE}{endpoint}"
    print(f"Testing {method} {url} ...", end=" ")
    try:
        if method == "GET":
            resp = requests.get(url, timeout=15)
        else:
            resp = requests.post(url, json=json_body, timeout=30)
        
        if resp.status_code == 200:
            print("OK ✅")
            return True
        else:
            print(f"FAILED ❌ (Status: {resp.status_code})")
            print(f"  Response: {resp.text[:200]}")
            return False
    except Exception as e:
        print(f"ERROR 💥 ({e})")
        return False

def run_diagnostics():
    print("=== MarketMind AI API Diagnostics ===\n")
    
    # 1. Health
    test_endpoint("/health")
    
    print("\nWaiting 30s for background models to initialize...")
    import time
    time.sleep(30)
    
    # 2. Stock Quote
    test_endpoint("/stock/RELIANCE")
    test_endpoint("/stock/TCS")
    
    # 3. Risk Engine
    test_endpoint("/risk/RELIANCE")
    
    # 4. Prediction Engine (POST)
    test_endpoint("/predict/RELIANCE", method="POST")
    
    # 5. Sentiment Engine
    test_endpoint("/sentiment/RELIANCE")
    
    # 6. Chatbot
    chat_body = {"message": "Hello MarketMind!", "history": []}
    test_endpoint("/chat", method="POST", json_body=chat_body)

if __name__ == "__main__":
    run_diagnostics()
