import os
import pytesseract
from PIL import Image
import cv2
import numpy as np
import re
import json
from integrations.qb_client import create_qb_invoice, qb

# Get Tesseract path from environment or use default
tesseract_cmd = os.getenv("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if os.path.exists(tesseract_cmd):
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

seen_file = os.path.join(os.path.dirname(__file__), "..", "data", "seen_invoices.json")
seen_invoices = set(json.load(open(seen_file))) if os.path.exists(seen_file) else set()

client_rules = {
    "clientA": {
        "invoice": r"\b\d{7}\b",
        "total": r"\$\d+\.\d{2}",
        "date": r"\d{1,2}/\d{1,2}/\d{4}"
    },
    "clientB": {
        "invoice": r"INV-\d{4}-\d+",
        "total": r"Total\s*\$?\d+\.\d{2}",
        "date": r"\d{4}-\d{2}-\d{2}"
    }
}

# Extraction function
def extract_invoice_data(text, rules):

    invoice_match = re.search(rules["invoice"], text)
    total_match = re.search(rules["total"], text)
    date_matches = re.findall(rules["date"], text)

    invoice_number = invoice_match.group() if invoice_match else "Not Found"
    total_amount = total_match.group() if total_match else "Not Found"
    issue_date = date_matches[0] if date_matches else "Not Found"

    return {
        "invoice_number": invoice_number,
        "total_amount": total_amount,
        "issue_date": issue_date
    }

def process_invoice(image_path, current_client):
    rules = client_rules[current_client]

# OCR preprocessing
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    processed_img = Image.fromarray(thresh)

    text = pytesseract.image_to_string(processed_img)
    result = extract_invoice_data(text, rules)
    print(result)
    invoice_number = result["invoice_number"]
    total_amount = result["total_amount"]
    issue_date = result["issue_date"]
    print("OCR TEXT:")
    print(text)

# Validation
    errors = []
    status = ""

    if invoice_number == "Not Found":
        errors.append("Missing Invoice Number")

    if total_amount == "Not Found":
        errors.append("Missing Total")

    if issue_date == "Not Found":
        errors.append("Missing Date")

    if invoice_number != "Not Found" and invoice_number in seen_invoices:
        errors.append("Duplicate Invoice")

    if errors:
        status = "Error: " + ", ".join(errors)
    else:
        status = "Valid"
        seen_invoices.add(invoice_number)
        json.dump(list(seen_invoices), open(seen_file, "w"))
    print("STATUS:", status)
    
    if status == "Valid":
        print("Sending to QuickBooks")
        create_qb_invoice(result, qb)

    return {
        "invoice_number": invoice_number,
        "total_amount": total_amount,
        "issue_date": issue_date,
        "status": status,
        "client": current_client
    }
