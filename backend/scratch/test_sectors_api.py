import requests

def test_sectors():
    url = "http://localhost:8001/api/sectors"
    print(f"Testing Sectors API at {url}...")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Received {len(data)} sectors.")
            if len(data) > 0:
                print(f"Sample Sector: {data[0]}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    test_sectors()
