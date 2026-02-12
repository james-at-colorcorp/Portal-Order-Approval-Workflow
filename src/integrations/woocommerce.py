import os
import hmac
import hashlib
import base64
import requests
import time
from dotenv import load_dotenv

load_dotenv()

class WooCommerceClient:
    def __init__(self):
        self.url = os.getenv("WC_URL").rstrip('/') + "/wp-json/wc/v3"
        self.consumer_key = os.getenv("WC_CONSUMER_KEY")
        self.consumer_secret = os.getenv("WC_CONSUMER_SECRET")

    def get_orders(self, per_page=10, status='any'):
        """Fetch orders from WooCommerce manually."""
        endpoint = f"{self.url}/orders"
        params = {
            "per_page": per_page,
            "status": status,
            "consumer_key": self.consumer_key,
            "consumer_secret": self.consumer_secret
        }
        
        print(f"Attempting manual auth request to {endpoint}...")
        response = requests.get(endpoint, params=params)
        
        if response.status_code != 200:
            print(f"Direct params failed ({response.status_code}). Trying Basic Auth header...")
            auth_str = f"{self.consumer_key}:{self.consumer_secret}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()
            headers = {
                "Authorization": f"Basic {encoded_auth}"
            }
            # Remove keys from params to avoid conflict
            clean_params = {"per_page": per_page, "status": status}
            response = requests.get(endpoint, headers=headers, params=clean_params)

        response.raise_for_status()
        return response.json()

    def get_order(self, order_id):
        """Fetch a single order by ID."""
        endpoint = f"{self.url}/orders/{order_id}"
        params = {
            "consumer_key": self.consumer_key,
            "consumer_secret": self.consumer_secret
        }
        response = requests.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()
