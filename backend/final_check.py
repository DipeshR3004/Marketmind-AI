import requests
import sys

def verify():
    base_url = "http://localhost:8001/api"
    print(f"Checking {base_url}/chat ...")
    try:
        r = requests.post(
            f"{base_url}/chat", 
            json={"message": "What is an RSI?", "history": []}, 
            timeout=60
        )
        if r.status_code == 200:
            print("Chatbot OK ✅")
            print(f"Reply: {r.json().get('reply')[:100]}...")
        else:
            print(f"Chatbot FAILED ❌ Status: {r.status_code}")
            print(f"Response: {r.text}")
    except Exception as e:
        print(f"Chatbot ERROR 💥: {e}")

if __name__ == "__main__":
    verify()
