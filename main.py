import os
import nest_asyncio
from dotenv import load_dotenv
from llama_parse import LlamaParse
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

# 1. Setup
load_dotenv()
nest_asyncio.apply()

# 2. Define the "Perfect Data Structure"
class InvoiceItem(BaseModel):
    description: str = Field(description="Name of the item purchased")
    quantity: int = Field(description="Count of items")
    unit_price: float = Field(description="Price per single item")
    total_price: float = Field(description="Total line item price")

class InvoiceData(BaseModel):
    invoice_number: str = Field(description="The invoice ID/Number")
    date: str = Field(description="Invoice Date")
    vendor_name: str = Field(description="Who sent the invoice")
    items: list[InvoiceItem] = Field(description="List of all line items in the invoice")
    total_amount: float = Field(description="Final total amount of invoice")

# 3. The Vision Step (LlamaParse)
def parse_pdf(file_path):
    print(f"👀 Scanning {file_path}...")
    # Passing API key directly (or it grabs from environment if set)
    parser = LlamaParse(
        result_type="markdown", 
        verbose=True
    )
    documents = parser.load_data(file_path)
    return documents[0].text 

# 4. The Extraction Step (UPDATED MODEL HERE)
def extract_structured_data(raw_text):
    print("🧠 Extracting data with Llama 3.3...")
    
    # --- CHANGE IS HERE: Updated to the newest Groq model ---
    llm = ChatGroq(
        model="llama-3.3-70b-versatile", 
        temperature=0
    )
    
    structured_llm = llm.with_structured_output(InvoiceData)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert accountant. Extract data from this invoice text. Return a JSON object with a true list of items,  after extracting the values from  total amount you must add the values and return the sum do not sent mathimatical equation the list."),
        ("human", "{text}"),
    ])
    
    chain = prompt | structured_llm
    return chain.invoke({"text": raw_text})
PURCHASE_ORDER_DB = {
    "PO-999": {
        "vendor": "Ali Tech Solutions",
        "approved_items": {
            # FIXED: Changed 25000 to 2500 (So $3000 will be detected as OVERCHARGED)
            "Macbook Pro 16-inch": {"price": 2500.00, "qty_ordered": 2},
            "Wireless Mouse":      {"price": 20.00,   "qty_ordered": 5}
        }
    }
}

def check_fraud(invoice_json):
    print("🕵️‍♂️ Starting Audit...")
    
    invoice_items = invoice_json.items 
    flags = [] 

    for item in invoice_items:
        item_name = item.description
        item_price = item.unit_price
        item_qty = item.quantity
        
        # Check against DB
        po_data = PURCHASE_ORDER_DB["PO-999"]["approved_items"].get(item_name)
        
        if not po_data:
            flags.append(f"❌ UNKNOWN ITEM: '{item_name}' was never ordered!")
            continue

        # Check Price
        approved_price = po_data["price"]
        if item_price > approved_price:
            diff = item_price - approved_price
            flags.append(f"💰 OVERCHARGED: '{item_name}' - Billed ${item_price}, Approved ${approved_price}. (Difference: ${diff})")
        elif item_price < approved_price:
            diff = approved_price - item_price
            flags.append(f"💸 UNDERCHARGED: '{item_name}' - Billed ${item_price}, Approved ${approved_price}. (Difference: ${diff})")

        # Check Quantity
        approved_qty = po_data["qty_ordered"]
        if item_qty != approved_qty:
            flags.append(f"📦 QUANTITY MISMATCH: '{item_name}' - Billed {item_qty}, Ordered {approved_qty}.")

    # --- THE CRITICAL FIX IS HERE ---
    # Return the LIST 'flags', do not return a string!
    if not flags:
        return ["✅ Audit Passed. No fraud detected."]
    else:
        return flags
# --- RUN IT ---
if __name__ == "__main__":
    # Ensure you have 'sample_invoice.pdf' in the folder
    try:
        raw_markdown = parse_pdf("sample_invoice.pdf")
        final_data = extract_structured_data(raw_markdown)
        
        print("\n✅ FINAL STRUCTURED JSON:")
        invoice_json = final_data.model_dump_json(indent=2)

        print(invoice_json)
        audit_result = check_fraud(final_data)
        print("\n📋 AUDIT RESULT:")
        print(audit_result)

    except Exception as e:
        print(f"\n❌ Error: {e}")