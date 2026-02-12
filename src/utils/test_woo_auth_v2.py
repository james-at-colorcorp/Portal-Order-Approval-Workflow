import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_auth():
    url = os.getenv("WC_URL").rstrip('/') + "/wp-json/wc/v3"
    key = os.getenv("WC_CONSUMER_KEY")
    secret = os.getenv("WC_CONSUMER_SECRET")
    
    # Try a simple root request to see if we can even see the API
    print(f"Testing Shop info: {url}")
    try:
        # Some servers prefer this over orders for initial testing
        r = requests.get(url, auth=(key, secret))
        print(f"Status: {r.status_code}")
        print(f"Response: {r.text[:200]}...")
    except Exception as e:
        print(f"Error: {e}")

    # Try specific HTTP vs HTTPS check
    if url.startswith("https"):
        http_url = url.replace("https", "http")
        print(f"\nTesting HTTP fallback: {http_url}")
        try:
            r = requests.get(http_url, auth=(key, secret), params={"per_page": 1})
            print(f"Status: {r.status_code}")
            print(f"Response: {r.text[:200]}...")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_auth()
