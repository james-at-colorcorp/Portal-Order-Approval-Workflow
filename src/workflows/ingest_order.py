import os
import sys
import json
from dotenv import load_dotenv

# Add src to path just in case
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from integrations.monday import MondayClient
from integrations.woocommerce import WooCommerceClient
from utils.flatten import flatten_order

load_dotenv()

# Constants for the v1 Board
BOARD_ID = "18399594498"
GROUP_ID = "topics" # Active Projects group

# Sub-item Variable Column Mapping
VAR_COLUMNS = [
    {"desc": "text_mm0gabky", "val": "text_mm0gw28q"}, # Var 1
    {"desc": "text_mm0gpktc", "val": "text_mm0gwxwy"}, # Var 2
    {"desc": "text_mm0gqbdq", "val": "text_mm0g8pzm"}, # Var 3
    {"desc": "text_mm0gx49z", "val": "text_mm0gjqk3"}, # Var 4
    {"desc": "text_mm0ga0te", "val": "text_mm0gxdp1"}, # Var 5
    {"desc": "text_mm0gg6a1", "val": "text_mm0gtxss"}, # Var 6
    {"desc": "text_mm0gwgp0", "val": "text_mm0gq3bm"}, # Var 7
    {"desc": "text_mm0gw6nt", "val": "text_mm0g3mqc"}, # Var 8
]

# Main Board Column IDs
COL_STORE_NAME = "text_mm0f2h9j"
COL_ORDER_DATE = "date_mm0f9bxz"
COL_CUST_NAME = "text_mm0f4yk2"
COL_CUST_EMAIL = "email_mm0fv8re"
COL_ORDER_TOTAL = "numeric_mm0f3q0b"
COL_SHIPPING_ADDR = "long_text_mm0fwbh7"
COL_WOO_STATUS = "color_mm0fmtzf"
COL_RAW_DATA = "long_text_mm0fcrke"
COL_QUANTITY = "numeric_mm0f6de" # This is on the sub-item board

def ingest_order(order_number):
    print(f"--- Starting Ingestion for Order {order_number} ---")
    
    # 1. Fetch from WooCommerce
    woo = WooCommerceClient()
    # Note: WooCommerceClient.get_orders(search=...) is better, but our simple client just has get_orders.
    # We'll use the search logic from fetch_specific_order.py or use the client we have.
    # Actually let's assume the client can handle it or just use the logic directly.
    
    # For MVP, we'll use a direct request to get the exact order
    response = woo.get_orders(per_page=1, status='any') # This is just recent orders. 
    # Let's fix the client approach:
    url = f"{woo.url}/orders"
    params = {
        "search": order_number,
        "consumer_key": woo.consumer_key,
        "consumer_secret": woo.consumer_secret
    }
    import requests
    r = requests.get(url, params=params)
    r.raise_for_status()
    orders = r.json()
    
    # Precise match
    raw_order = next((o for o in orders if o.get('number') == order_number), None)
    
    if not raw_order:
        print(f"Error: Could not find order {order_number}")
        return
    
    # 2. Flatten Order
    order_data = flatten_order(raw_order)
    
    # 3. Prepare Monday Sync
    monday = MondayClient()
    
    # Map Status
    status_map = {
        "on-hold": "On Hold",
        "pending": "Pending",
        "processing": "Processing",
        "completed": "Completed",
        "cancelled": "Cancelled",
        "failed": "Failed"
    }
    monday_status = status_map.get(order_data['Status'], "Pending")

    # Main Item Column Values
    main_values = {
        COL_STORE_NAME: order_data['Customer']['StoreNumber'] or order_data['Customer']['Company'],
        COL_CUST_NAME: order_data['Customer']['FullName'],
        COL_CUST_EMAIL: {"email": order_data['Customer']['Email'], "text": order_data['Customer']['Email']},
        COL_ORDER_TOTAL: order_data['Total'],
        COL_SHIPPING_ADDR: f"{order_data['Customer']['ShippingAddress']['Address1']}, {order_data['Customer']['ShippingAddress']['City']}, {order_data['Customer']['ShippingAddress']['Postcode']}, {order_data['Customer']['ShippingAddress']['Country']}",
        COL_WOO_STATUS: {"label": monday_status},
        COL_ORDER_DATE: {"date": order_data['OrderDate'].split('T')[0]},
        # For legacy, keep the raw data stringified if needed
        COL_RAW_DATA: json.dumps(order_data['Items'])
    }
    
    # Create Main Item
    print(f"Creating main order item: {order_number}")
    main_item_id = monday.create_item(BOARD_ID, GROUP_ID, order_number, main_values)
    print(f"Created main item with ID: {main_item_id}")
    
    # 4. Create Sub-items for Products
    for item in order_data['Items']:
        # SKU_Name format
        sku = item.get('SKU') or "NOSKU"
        name = item.get('Name') or "Unnamed Product"
        subitem_name = f"{sku}_{name}"
        
        # Sub-item columns
        sub_values = {
            COL_QUANTITY: item.get('Quantity', 1)
        }
        
        # Add variables up to 8
        for i, var in enumerate(item.get('Variables', [])[:8]):
            col_pair = VAR_COLUMNS[i]
            sub_values[col_pair["desc"]] = var["Description"]
            sub_values[col_pair["val"]] = var["Value"]
            
        print(f"  Adding sub-item: {subitem_name}")
        sub_id = monday.create_subitem(main_item_id, subitem_name, sub_values)
        print(f"  -> Created sub-item ID: {sub_id}")

    print(f"--- Ingestion Complete for {order_number} ---")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        ingest_order(sys.argv[1])
    else:
        print("Usage: python ingest_order.py CC-XXXX")
