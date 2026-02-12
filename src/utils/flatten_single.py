import json
import sys
from dateutil import parser
from urllib.parse import unquote

def normalize_order(order):
    """
    Normalize a single WooCommerce order into our desired flat structure.
    Adapted from src/utils/flatten.py logic.
    """
    
    # 1. Basic Info
    # Use 'number' (CC-xxxx) as OrderNumber, ID as OrderId
    order_number = order.get('number', '')
    
    # 2. Customer & Address
    billing = order.get('billing', {})
    shipping = order.get('shipping', {})
    
    # Prefer shipping first name/last name, fallback to billing
    first_name = shipping.get('first_name') or billing.get('first_name') or ''
    last_name = shipping.get('last_name') or billing.get('last_name') or ''
    full_name = f"{first_name} {last_name}".strip()
    
    email = billing.get('email') or ''
    phone = billing.get('phone') or shipping.get('phone') or ''
    
    # Company vs Store Name logic
    # In one of the samples, "company": "National Storage Collingwood"
    # "StoreNumber": "Collingwood" (derived)
    company = shipping.get('company') or billing.get('company') or ''
    
    # Simple derivation of Store Name from Company if possible, or just use Company
    # If company is "National Storage Collingwood", Store Name is "Collingwood"
    # But usually we just want the nice name. Let's just use Company as StoreName for now 
    # as per user instruction "Store name comes form the 'company' field"
    store_name = company
    
    # Address Construction
    addr_parts = [
        shipping.get('address_1'),
        shipping.get('address_2'),
        shipping.get('city'),
        shipping.get('postcode'),
        shipping.get('country')
    ]
    shipping_address = ", ".join([p for p in addr_parts if p])

    # 3. Line Items
    items = []
    for item in order.get('line_items', []):
        # Variable extraction
        variables = []
        for meta in item.get('meta_data', []):
            # Skip hidden meta
            if str(meta.get('key', '')).startswith('_'):
                continue
                
            variables.append({
                "Description": meta.get('display_key', meta.get('key')),
                "ValueRaw": meta.get('value'),
                "Value": meta.get('display_value', meta.get('value')) # Flattened often wants specific formatting, but simple is fine
            })
            
        items.append({
            "ItemId": item.get('id'),
            "Name": item.get('name'),
            "SKU": item.get('sku'),
            "Quantity": item.get('quantity'),
            "Price": float(item.get('price', 0) or 0),
            "Subtotal": item.get('subtotal'),
            "Total": item.get('total'),
            "Variables": variables
        })

    # 4. Shipping Method
    shipping_lines = order.get('shipping_lines', [])
    shipping_method = ""
    if shipping_lines:
        shipping_method = shipping_lines[0].get('method_title', '')

    normalized = {
        "OrderNumber": order_number,
        "OrderId": order.get('id'),
        "OrderDate": order.get('date_created'),
        "Status": order.get('status'),
        "Total": order.get('total'),
        "TotalTax": order.get('total_tax'),
        "Customer": {
            "FullName": full_name,
            "Email": email,
            "Phone": phone,
            "Company": company,
            "StoreName": store_name,
            "ShippingAddress": {
                "FullAddress": shipping_address,
                 # Keep broken down parts if needed
                "Address1": shipping.get('address_1'),
                "City": shipping.get('city'),
                "Postcode": shipping.get('postcode'),
                "Country": shipping.get('country')
            }
        },
        "ShippingMethod": shipping_method,
        "Items": items
    }
    
    return normalized

if __name__ == "__main__":
    # Read from temp_order.json (lines 3 onwards usually contains the JSON if we just read the file)
    # The previous output had "Searching..." logs. We should parse properly.
    
    try:
        with open("temp_order.json", "r") as f:
            content = f.read()
            # Find the first line starting with {
            json_str = ""
            for line in content.splitlines():
                if line.strip().startswith("{"):
                    json_str = line
                    break
            
            if not json_str:
                print("No JSON found in temp_order.json")
                exit(1)
                
            order_data = json.loads(json_str)
            
            flat = normalize_order(order_data)
            print(json.dumps(flat, indent=2))
            
            # Save to file for next step
            with open("temp_order_flat.json", "w") as out:
                json.dump(flat, out)
                
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
