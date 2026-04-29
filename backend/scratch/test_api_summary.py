import requests
import json

def test_api():
    url = "http://localhost:8001/api/predict/RELIANCE"
    print(f"Testing API at {url}...")
    try:
        # We use POST because the route is @router.post("/{symbol}")
        response = requests.post(url)
        if response.status_code == 200:
            data = response.json()
            print("\nAPI Response Keys:")
            print(data.keys())
            
            print("\nSmart Insight Snippet:")
            print(f"  Recommendation: {data.get('recommendation')}")
            print(f"  Reliability: {data.get('reliability_score')}")
            
            summary = data.get('summary', '').encode('ascii', 'ignore').decode()
            print(f"  Summary: {summary[:200]}...")
            if "DIVERGENCE" in summary.upper():
                print("  [SUCCESS] Divergence detected and explained!")
            else:
                print("  [INFO] No divergence detected for this specific result.")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    test_api()
