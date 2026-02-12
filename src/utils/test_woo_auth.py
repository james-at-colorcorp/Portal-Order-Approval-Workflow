import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_auth():
    url = os.getenv("WC_URL").rstrip('/') + "/wp-json/wc/v3/orders"
    key = os.getenv("WC_CONSUMER_KEY")
    secret = os.getenv("WC_CONSUMER_SECRET")
    
    print(f"Testing URL: {url}")
    print(f"Key starts with: {key[:10]}...")
    print(f"Secret starts with: {secret[:10]}...")
    
    # Method 1: Requests Auth (Basic)
    print("\n--- Method 1: Requests Basic Auth ---")
    try:
        r = requests.get(url, auth=(key, secret), params={"per_page": 1})
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            print("Success!")
            return
        else:
            print(f"Response: {r.text}")
    except Exception as e:
        print(f"Error: {e}")

    # Method 2: Raw URL params
    print("\n--- Method 2: URL Params Auth ---")
    try:
        params = {
            "consumer_key": key,
            "consumer_secret": secret,
            "per_page": 1
        }
        r = requests.get(url, params=params)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            print("Success!")
            return
        else:
            print(f"Response: {r.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_auth()
