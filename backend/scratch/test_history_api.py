import requests

def test_history():
    url = "http://localhost:8001/api/stock/RELIANCE/history"
    print(f"Testing History API at {url}...")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Received {len(data)} data points.")
            if len(data) > 0:
                print(f"First point: {data[0]}")
                print(f"Last point: {data[-1]}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    test_history()
