import json
import os

def generate_mock_order(order_number, variables_text):
    return {
        "id": 1000 + order_number,
        "number": f"cc-{order_number:05d}",
        "status": "processing",
        "date_created": "2024-03-20T10:00:00",
        "billing": {
            "company": f"Franchise Store {order_number}",
            "address_1": f"{order_number} Main St",
            "address_2": "Suite B",
            "city": "Brisbane",
            "state": "QLD",
            "postcode": "4000",
            "country": "AU",
            "email": f"store{order_number}@example.com",
            "phone": "0412345678"
        },
        "line_items": [
            {
                "id": 2000 + order_number,
                "name": "Custom Signage",
                "sku": "SIGN-001",
                "quantity": 2,
                "meta_data": [
                    {
                        "key": "VariablesText",
                        "value": variables_text
                    }
                ]
            }
        ]
    }

def main():
    mock_orders = [
        generate_mock_order(1, "Phone: 04 1234 5678\nHours: 9am to 5pm"),
        generate_mock_order(2, "Contact: (02) 9876 5432\nOpening: 10:00-22:00"),
        generate_mock_order(3, "Delivery: 0412 888 999\nTrading: Closed Sundays"),
        generate_mock_order(4, "Manager: 0422-333-444\nTimes: 7.30am - 4pm"),
        generate_mock_order(5, "Office: 61288887777\nHours: 8:30am-5:30pm"),
        generate_mock_order(6, "Support: 0399998888\nHours: 9am to 5pm"),
        generate_mock_order(7, "Mobile: +61 411 222 333\nHours: 24/7"),
        generate_mock_order(8, "Phone: 02 1234 5678\nHours: closed public holidays"),
        generate_mock_order(9, "Direct: 0400 000 000\nHours: 9:00am - 12:00pm"),
        generate_mock_order(10, "Emergency: 0455 555 555\nHours: 10pm - 6am")
    ]
    
    os.makedirs("/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/woocommerce_raw/", exist_ok=True)
    output_path = "/Users/james.pye/_dev/Portal-Order-Approval-Workflow/samples/woocommerce_raw/orders_mock.json"
    with open(output_path, "w") as f:
        json.dump(mock_orders, f, indent=2)
    print(f"Generated 10 mock orders at {output_path}")

if __name__ == "__main__":
    main()
