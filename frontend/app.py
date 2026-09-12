import streamlit as st
import tempfile
from invoice_engine.invoice_engine import process_invoice
import json

st.set_page_config(page_title="Invoice Automation", layout="centered")

st.title("Invoice Automation System")

st.markdown("Upload an invoice and extract structured data.")

client = st.selectbox(
    "Select Client Format",
    ["clientA", "clientB"]
)

uploaded_file = st.file_uploader("Upload Invoice Image", type=["png", "jpg", "jpeg"])

if uploaded_file:

    st.image(uploaded_file, caption="Uploaded Invoice", use_column_width=True)

    if st.button("Process Invoice"):

        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            tmp.write(uploaded_file.read())
            temp_path = tmp.name

        result = process_invoice(temp_path, client)

        st.subheader("📊 Extraction Result")

        if "Error" in result["status"]:
            st.error(result["status"])
        else:
            st.success("Invoice Valid ✅")

        st.json(result)
