import os
import requests
import json
import base64
from dotenv import load_dotenv

load_dotenv()

class WooCommerceClient:
    def __init__(self):
        # Clean URL
        self.base_url = os.getenv("WC_URL").rstrip('/')
        if not self.base_url.endswith("/wp-json/wc/v3"):
            self.base_url += "/wp-json/wc/v3"
            
        self.consumer_key = os.getenv("WC_CONSUMER_KEY")
        self.consumer_secret = os.getenv("WC_CONSUMER_SECRET")

    def _get_auth_headers(self):
        auth_str = f"{self.consumer_key}:{self.consumer_secret}"
        encoded_auth = base64.b64encode(auth_str.encode()).decode()
        return {"Authorization": f"Basic {encoded_auth}"}

    def get_orders_by_search(self, search_term):
        """Search orders by a generic search term (e.g., CC-0401)"""
        endpoint = f"{self.base_url}/orders"
        params = {
            "search": search_term,
            "consumer_key": self.consumer_key,
            "consumer_secret": self.consumer_secret
        }
        
        # Try param auth first as it's often more reliable with some setups
        print(f"Searching for order {search_term}...")
        response = requests.get(endpoint, params=params)
        
        if response.status_code == 401 or response.status_code == 403:
             print("Key param auth failed, trying Basic Auth header...")
             headers = self._get_auth_headers()
             response = requests.get(endpoint, headers=headers, params={"search": search_term})

        response.raise_for_status()
        return response.json()

def fetch_order(order_number):
    client = WooCommerceClient()
    orders = client.get_orders_by_search(order_number)
    
    # Filter exact match on 'number' field just in case search is fuzzy
    exact_match = next((order for order in orders if order.get('number') == order_number), None)
    
    if exact_match:
        print(f"Found order: {exact_match.get('id')} - {exact_match.get('number')}")
        return exact_match
    else:
        print(f"No exact match found for order number: {order_number}")
        return None

if __name__ == "__main__":
    import sys
    
    # Allow passing order number via CLI for testing
    order_num = "CC-0401"
    if len(sys.argv) > 1:
        order_num = sys.argv[1]
        
    order_data = fetch_order(order_num)
    
    if order_data:
        # Just print JSON to stdout so we can pipe it or read it
        print(json.dumps(order_data))
    else:
        exit(1)
