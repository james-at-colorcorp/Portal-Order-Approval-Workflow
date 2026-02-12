import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_auth_with_headers():
    url = os.getenv("WC_URL").rstrip('/') + "/wp-json/wc/v3/orders"
    key = os.getenv("WC_CONSUMER_KEY")
    secret = os.getenv("WC_CONSUMER_SECRET")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    print(f"Testing URL with User-Agent: {url}")
    try:
        r = requests.get(url, auth=(key, secret), headers=headers, params={"per_page": 1})
        print(f"Status: {r.status_code}")
        print(f"Response: {r.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_auth_with_headers()
