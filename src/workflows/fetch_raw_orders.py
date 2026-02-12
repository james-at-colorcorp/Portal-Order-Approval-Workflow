import json
import os
from src.integrations.woocommerce import WooCommerceClient

def main():
    client = WooCommerceClient()
    print("Fetching orders from WooCommerce...")
    try:
        orders = client.get_orders(per_page=10)
        print(f"Successfully fetched {len(orders)} orders.")
        
        output_path = "/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/woocommerce_raw/orders_raw.json"
        with open(output_path, "w") as f:
            json.dump(orders, f, indent=2)
        print(f"Saved raw orders to {output_path}")
    except Exception as e:
        print(f"Error fetching orders: {e}")

if __name__ == "__main__":
    main()
