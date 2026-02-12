import re
import json

LANDLINE_AREAS = {"02", "03", "07", "08"}

def digits_only(s):
    return re.sub(r'\D+', '', str(s or ""))

def looks_like_timey(text):
    # Checks for things that look like times or ranges
    return bool(re.search(r'(\b\d{1,2}[:.]?\d{0,2}\s*(?:am|pm)\b|\b(?:[01]?\d|2[0-3])[:.]\d{2}\b|\bto\b|–|—|-)', text, re.IGNORECASE))

def format_au_mobile_from_digits(d):
    digits = digits_only(d)
    if digits.startswith("61"):
        digits = "0" + digits[2:]
    if len(digits) == 9 and digits.startswith("4"):
        digits = "0" + digits
    if len(digits) != 10 or not digits.startswith("04"):
        return None
    return f"{digits[0:4]} {digits[4:7]} {digits[7:10]}"

def format_au_landline_from_digits(d):
    digits = digits_only(d)
    if digits.startswith("61"):
        digits = "0" + digits[2:]
    if len(digits) != 10 or not digits.startswith("0"):
        return None
    area = digits[0:2]
    if area not in LANDLINE_AREAS:
        return None
    return f"({area}) {digits[2:6]} {digits[6:10]}"

def normalise_phones_in_text(text):
    if not text or not isinstance(text, str):
        return text

    # Pass 1: mobiles
    def mobile_repl(m):
        f = format_au_mobile_from_digits(m.group(0))
        return f if f else m.group(0)
    
    out = re.sub(r'[+()0-9][0-9()\s-]{7,}', mobile_repl, text)

    # Pass 2: landlines (skip already-formatted)
    def landline_repl(m):
        match_str = m.group(0)
        if re.match(r'^\(0[2378]\)\s\d{4}\s\d{4}$', match_str) or re.match(r'^04\d{2}\s\d{3}\s\d{3}$', match_str):
            return match_str
        f = format_au_landline_from_digits(match_str)
        return f if f else match_str

    out = re.sub(r'[+()0-9][0-9()\s-]{7,}', landline_repl, out)
    return out

def to_minutes(token):
    t = token.strip().lower()
    t = re.sub(r'(\d)\.(\d)', r'\1:\2', t) # 7.30 -> 7:30

    d = digits_only(t)
    has_am = "am" in t
    has_pm = "pm" in t

    if has_am or has_pm:
        m = re.search(r'(\d{1,2})(?::(\d{2}))?', t)
        if not m:
            return None
        h = int(m.group(1))
        min_val = int(m.group(2)) if m.group(2) else 0

        if h == 12 and has_am:
            h = 0
        if h != 12 and has_pm:
            h += 12

        if h < 0 or h > 23 or min_val < 0 or min_val > 59:
            return None
        return h * 60 + min_val

    # Fallback for 24h or plain numbers
    if re.match(r'^\d{3,4}$', d):
        num = int(d)
        h = num // 100
        min_val = num % 100
        if 0 <= h <= 23 and 0 <= min_val <= 59:
            return h * 60 + min_val
    
    m24 = re.match(r'^(\d{1,2}):(\d{2})$', t)
    if m24:
        h = int(m24.group(1))
        min_val = int(m24.group(2))
        if 0 <= h <= 23 and 0 <= min_val <= 59:
            return h * 60 + min_val
    
    return None

def minutes_to_12h(mins):
    h = mins // 60
    m = mins % 60
    suffix = "pm" if h >= 12 else "am"
    h = h % 12
    if h == 0:
        h = 12
    mm = str(m).zfill(2)
    return f"{h}:{mm}{suffix}"

def normalise_one_range(snippet):
    range_rx = r'([0-9:+.\sapm]{2,})\s*(?:to|–|—|-)\s*([0-9:+.\sapm]{2,})'
    m = re.search(range_rx, snippet, re.IGNORECASE)
    if not m:
        return None

    raw_start = m.group(1)
    raw_end = m.group(2)

    t1 = to_minutes(raw_start)
    t2 = to_minutes(raw_end)

    if t1 is None or t2 is None:
        return None

    # SMART INFERENCE
    start_has_suffix = bool(re.search(r'am|pm', raw_start, re.IGNORECASE))
    end_is_pm = bool(re.search(r'pm', raw_end, re.IGNORECASE))

    if not start_has_suffix and end_is_pm and t1 < 12 * 60:
        if t1 + 12 * 60 < t2:
            t1 += 12 * 60

    return snippet.replace(m.group(0), f"{minutes_to_12h(t1)} - {minutes_to_12h(t2)}")

def normalise_hours_in_text(desc, val):
    if not val or not isinstance(val, str):
        return val

    desc_looks_like_hours = bool(re.search(r'\bhour\b', desc, re.IGNORECASE))
    value_looks_timey = looks_like_timey(val)
    if not desc_looks_like_hours and not value_looks_timey:
        return val

    if re.match(r'^\s*(closed|closed\s+public\s*holidays?)\s*$', val.strip(), re.IGNORECASE):
        return "CLOSED"

    out = re.sub(r'\bclosed\b', 'CLOSED', val, flags=re.IGNORECASE)

    for _ in range(5):
        replaced = normalise_one_range(out)
        if not replaced:
            break
        out = replaced
    return out

def extract_store_number(order):
    """Attempt to extract store number from company name or meta data."""
    shipping_company = order.get("shipping", {}).get("company", "")
    billing_company = order.get("billing", {}).get("company", "")
    
    # Try to find a number in the company name
    match = re.search(r'\d+', shipping_company)
    if match:
        return match.group(0)
    
    match = re.search(r'\d+', billing_company)
    if match:
        return match.group(0)
    
    # Fallback: check if the name is just a location
    if shipping_company.startswith("National Storage "):
        return shipping_company.replace("National Storage ", "").strip()
    
    return ""

def flatten_order(order):
    """
    Flattens a WooCommerce order into a single object with nested items.
    One object per Order.
    """
    shipping = order.get("shipping", {})
    billing = order.get("billing", {})
    
    customer_name = f"{shipping.get('first_name', '')} {shipping.get('last_name', '')}".strip()
    if not customer_name:
        customer_name = f"{billing.get('first_name', '')} {billing.get('last_name', '')}".strip()

    flattened_order = {
        "OrderNumber": order.get("number"),
        "OrderId": order.get("id"),
        "OrderDate": order.get("date_created"),
        "Status": order.get("status"),
        "Total": order.get("total"),
        "TotalTax": order.get("total_tax"),
        "Customer": {
            "FullName": customer_name,
            "Email": billing.get("email") or shipping.get("email"),
            "Phone": billing.get("phone") or shipping.get("phone"),
            "Company": shipping.get("company") or billing.get("company"),
            "StoreNumber": extract_store_number(order),
            "ShippingAddress": {
                "Address1": shipping.get("address_1"),
                "Address2": shipping.get("address_2"),
                "City": shipping.get("city"),
                "State": shipping.get("state"),
                "Postcode": shipping.get("postcode"),
                "Country": shipping.get("country"),
            }
        },
        "Items": []
    }

    for item in order.get("line_items", []):
        flattened_item = {
            "ItemId": item.get("id"),
            "Name": item.get("name"),
            "SKU": item.get("sku"),
            "Quantity": item.get("quantity"),
            "Price": item.get("price"),
            "Subtotal": item.get("subtotal"),
            "Total": item.get("total"),
            "Variables": []
        }

        # Process metadata with de-duplication
        processed_variable_keys = set()
        
        # 1. Check for _wapf_meta first as it usually contains the clean labels
        for meta in item.get("meta_data", []):
            if meta.get("key") == "_wapf_meta" and isinstance(meta.get("value"), dict):
                for sub_key, sub_val in meta.get("value").items():
                    if isinstance(sub_val, dict) and "label" in sub_val and "value" in sub_val:
                        label = sub_val["label"]
                        v = sub_val["value"]
                        val = normalise_phones_in_text(v)
                        val = normalise_hours_in_text(label, val)
                        
                        flattened_item["Variables"].append({
                            "Description": label,
                            "ValueRaw": v,
                            "Value": val
                        })
                        processed_variable_keys.add(label)

        # 2. Process other meta data, skipping those already handled or internal
        for meta in item.get("meta_data", []):
            key = meta.get("key")
            display_key = meta.get("display_key", key)
            raw_val = meta.get("value")
            display_val = meta.get("display_value", raw_val)
            
            # Skip handled or internal
            if key == "_wapf_meta" or (isinstance(key, str) and key.startswith("_")):
                continue
            if display_key in processed_variable_keys:
                continue
            
            if isinstance(display_val, str):
                val = normalise_phones_in_text(display_val)
                val = normalise_hours_in_text(display_key, val)
                flattened_item["Variables"].append({
                    "Description": display_key,
                    "ValueRaw": display_val,
                    "Value": val
                })
                processed_variable_keys.add(display_key)

        flattened_order["Items"].append(flattened_item)

    return flattened_order
