# logic.py

# This represents your company's internal database (The Truth)
# We agreed to buy Macbooks for $2500, NOT $3000.
PURCHASE_ORDER_DB = {
    "PO-999": {
        "vendor": "Ali Tech Solutions",
        "approved_items": {
            "Macbook Pro 16-inch": {"price": 2500.00, "qty_ordered": 2},
            "Wireless Mouse":      {"price": 20.00,   "qty_ordered": 5}
        }
    }
}

def check_fraud(invoice_json):
    print("🕵️‍♂️ Starting Audit...")
    
    # 1. Get the list of items from the AI output
    # Note: accessing .dict() makes it easier to work with Pydantic models
    invoice_items = invoice_json.items 
    
    flags = [] # We will store errors here

    # 2. Loop through every item in the invoice
    for item in invoice_items:
        item_name = item.description
        item_price = item.unit_price
        item_qty = item.quantity
        
        # 3. Check if the item exists in our PO
        # (In a real app, you'd match via SKU/ID, but name works for this demo)
        po_data = PURCHASE_ORDER_DB["PO-999"]["approved_items"].get(item_name)
        
        if not po_data:
            flags.append(f"❌ UNKNOWN ITEM: '{item_name}' was never ordered!")
            continue

        # 4. Check Price (The Fraud Check)
        approved_price = po_data["price"]
        if item_price > approved_price:
            diff = item_price - approved_price
            flags.append(f"💰 OVERCHARGED: '{item_name}' - Billed ${item_price}, Approved ${approved_price}. (Difference: ${diff})")

        # 5. Check Quantity
        approved_qty = po_data["qty_ordered"]
        if item_qty != approved_qty:
            flags.append(f"📦 QUANTITY MISMATCH: '{item_name}' - Billed {item_qty}, Ordered {approved_qty}.")

    # 6. Final Verdict
    if not flags:
        return "✅ Audit Passed. No fraud detected."
    else:
        return "\n".join(flags)