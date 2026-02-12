import json
import os
import sys
from src.utils.flatten import flatten_order

def main():
    raw_dir = "/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/woocommerce_raw/"
    
    json_files = [f for f in os.listdir(raw_dir) if f.endswith(".json") and f != "orders_mock.json"]
    
    if not json_files:
        print("No real order data found in samples/woocommerce_raw/. Using mocks.")
        json_files = ["orders_mock.json"]
    
    all_flattened = []
    total_orders = 0
    for filename in json_files:
        path = os.path.join(raw_dir, filename)
        print(f"Processing {path}...")
        with open(path, "r") as f:
            data = json.load(f)
            # Handle both list of orders and single order object
            orders = data if isinstance(data, list) else [data]
            total_orders += len(orders)
            
            for order in orders:
                flattened = flatten_order(order)
                all_flattened.append(flattened)

    output_path = "/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/flattened_orders/flattened_orders.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(all_flattened, f, indent=2)
    
    print(f"Successfully flattened {total_orders} orders into {len(all_flattened)} rows.")
    print(f"Saved to {output_path}")

if __name__ == "__main__":
    # Add project root to path for imports
    sys.path.append(os.getcwd())
    main()
