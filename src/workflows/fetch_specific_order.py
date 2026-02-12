import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def fetch_specific_order(order_number):
    url = os.getenv("WC_URL").rstrip('/') + "/wp-json/wc/v3/orders"
    key = os.getenv("WC_CONSUMER_KEY")
    secret = os.getenv("WC_CONSUMER_SECRET")
    
    print(f"Searching for order number: {order_number}")
    
    # Try searching for the order number
    params = {
        "search": order_number,
        "consumer_key": key,
        "consumer_secret": secret
    }
    
    try:
        r = requests.get(url, params=params)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            orders = r.json()
            if not orders:
                print("No orders found with that search term.")
                # Try without CC- just in case
                if order_number.startswith("CC-"):
                    stripped = order_number[3:]
                    print(f"Trying without prefix: {stripped}")
                    params["search"] = stripped
                    r2 = requests.get(url, params=params)
                    if r2.status_code == 200:
                        orders = r2.json()
            
            if orders:
                print(f"Found {len(orders)} potential match(es).")
                for o in orders:
                    match_number = str(o.get('number', ''))
                    print(f"Match: ID={o.get('id')}, Number={match_number}")
                    if match_number.lower() == order_number.lower():
                        output_path = f"/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/woocommerce_raw/order_{match_number}.json"
                        with open(output_path, "w") as f:
                            json.dump(o, f, indent=2)
                        print(f"Saved order data to {output_path}")
                        return o
            else:
                print("Final: No matches found.")
        else:
            print(f"Error Response: {r.text}")
    except Exception as e:
        print(f"Error: {e}")
    return None

if __name__ == "__main__":
    fetch_specific_order("cc-0312")
