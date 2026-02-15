import streamlit as st
import tempfile
import os
from main import parse_pdf, extract_structured_data, check_fraud

# Page Config
st.set_page_config(page_title="AI Procurement Auditor", layout="wide")

# Title and Description
st.title("🕵️‍♂️ Autonomous Procurement Auditor")
st.markdown("""
This AI Agent automates the **3-Way Match** process:
1. **Reads** PDF Invoices using Computer Vision (LlamaParse).
2. **Extracts** structured data using LLMs (Groq Llama 3).
3. **Audits** against the Purchase Order Database to detect fraud.
""")

# Sidebar for the "Approved" Database (Just to show the user)
st.sidebar.header("📂 Internal PO Database")
st.sidebar.json({
    "PO-999": {
        "Vendor": "Ali Tech Solutions",
        "Approved Items": [
            {"Item": "Macbook Pro", "Price": 2500},
            {"Item": "Mouse", "Price": 20}
        ]
    }
})

# File Uploader
uploaded_file = st.file_uploader("Upload Vendor Invoice (PDF)", type="pdf")

if uploaded_file is not None:
    # Save the file temporarily so LlamaParse can read it
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_file_path = tmp_file.name

    st.info("🔄 AI Agent is scanning the document... (This takes 5-10 seconds)")
    
    try:
        # 1. Run Parser
        raw_markdown = parse_pdf(tmp_file_path)
        
        # 2. Run Extraction
        with st.spinner("🧠 Extracting and validating data structure..."):
            final_data = extract_structured_data(raw_markdown)
        
        # 3. Display Extracted Data
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📄 Extracted Invoice Data")
            # Show specific fields prettily
            st.metric("Invoice Number", final_data.invoice_number)
            st.metric("Vendor", final_data.vendor_name)
            st.metric("Total Amount", f"${final_data.total_amount}")
        
        with col2:
            st.subheader("📦 Line Items Detected")
            # Convert list of objects to a clean table
            items_list = [item.dict() for item in final_data.items]
            st.dataframe(items_list)

        # 4. Run Audit Logic
        st.divider()
        st.subheader("📋 Audit Verdict")
        
        audit_results = check_fraud(final_data)
        
        # Check if the result list contains "Audit Passed"
        if any("Audit Passed" in msg for msg in audit_results):
            st.success("✅ AUDIT PASSED: No discrepancies found. Payment Approved.")
        else:
            st.error("❌ FRAUD / ERROR DETECTED")
            for msg in audit_results:
                st.warning(msg)
            
            # Bonus: The Action Button
            if st.button("📧 Draft Dispute Email"):
                st.code(f"""
Subject: URGENT: Discrepancy in Invoice {final_data.invoice_number}

Dear {final_data.vendor_name},

We received your invoice dated {final_data.date}. However, our automated audit system flagged the following issues:

{chr(10).join(audit_results)}

Please clarify or issue a corrected invoice immediately.

Regards,
Procurement Team
                """, language="text")

    except Exception as e:
        st.error(f"An error occurred: {e}")
    
    finally:
        # Cleanup temp file
        os.unlink(tmp_file_path)