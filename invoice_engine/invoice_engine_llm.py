import os
import json
import cv2
import numpy as np
import pytesseract
from datetime import datetime
import google.generativeai as genai
import fitz
import platform
from dateutil import parser
from paddleocr import PaddleOCR

# ---------------- INIT ---------------- #
paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en')

# Load Gemini API key from environment variable
genai_api_key = os.getenv("GEMINI_API_KEY")
if genai_api_key:
    genai.configure(api_key=genai_api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
else:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please set it in .env file.")

# ---------------- OCR ---------------- #
def run_paddle_ocr(img):
    result = paddle_ocr.ocr(img, cls=True)
    text = ""
    if result:
        for line in result:
            for word in line:
                text += word[1][0] + " "
    return text.strip()

def deskew(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    coords = np.column_stack(np.where(gray > 0))
    if len(coords) == 0:
        return image
    angle = cv2.minAreaRect(coords)[-1]
    angle = -(90 + angle) if angle < -45 else -angle
    (h, w) = image.shape[:2]
    M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
    return cv2.warpAffine(image, M, (w, h),
                          flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)

def run_ocr_pipeline(image):
    image = deskew(image)

    # Resize
    h, w = image.shape[:2]
    image = cv2.resize(image, (w*2, h*2))

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)

    tesseract_text = pytesseract.image_to_string(gray)
    paddle_text = run_paddle_ocr(image)

    print("\n[Tesseract]\n", tesseract_text[:200])
    print("\n[Paddle]\n", paddle_text[:200])

    # Merge instead of replace
    return (tesseract_text + "\n" + paddle_text).strip()

# ---------------- PDF ---------------- #
def pdf_to_images(pdf_path):
    doc = fitz.open(pdf_path)
    images = []
    for page in doc:
        pix = page.get_pixmap(dpi=300)
        img = np.frombuffer(pix.samples, dtype=np.uint8)
        img = img.reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        images.append(img)
    return images

# ---------------- NORMALIZATION ---------------- #
def normalize_date(date_str):
    if not date_str:
        return None
    try:
        dt = parser.parse(date_str, dayfirst=False)
        return dt.strftime("%Y-%m-%d")
    except:
        return None

def normalize_fields(data):
    # KEY FIX
    if "issue_date" in data and not data.get("invoice_date"):
        data["invoice_date"] = data["issue_date"]

    # Ensure all keys exist
    data.setdefault("invoice_number", None)
    data.setdefault("vendor_name", None)
    data.setdefault("customer_name", None)
    data.setdefault("invoice_date", None)
    data.setdefault("due_date", None)
    data.setdefault("line_items", [])
    data.setdefault("subtotal", 0)
    data.setdefault("tax", 0)
    data.setdefault("total_amount", 0)
    data.setdefault("currency", "USD")

    # Normalize date
    data["invoice_date"] = normalize_date(data.get("invoice_date"))

    return data

# ---------------- LLM ---------------- #
def extract_invoice_data(ocr_text: str) -> dict:
    prompt = f"""
You are an expert invoice parser.

Return ONLY JSON.

RULES:
- No explanation
- Use null if missing
- Fix OCR errors
- Amounts must be numbers

FIELDS:
{{
  "invoice_number": string or null,
  "vendor_name": string or null,
  "customer_name": string or null,
  "invoice_date": string or null,
  "due_date": string or null,
  "line_items": [
    {{
      "description": string,
      "quantity": number,
      "unit_price": number,
      "total": number
    }}
  ],
  "subtotal": number,
  "tax": number,
  "total_amount": number,
  "currency": string
}}

OCR TEXT:
\"\"\"
{ocr_text}
\"\"\"
"""

    for _ in range(3):
        response = model.generate_content(prompt)
        raw = response.text.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        try:
            return json.loads(raw.strip())
        except:
            continue

    return {}

# ---------------- VALIDATION ---------------- #
def validate_invoice(data):
    errors = []

    if not data.get("invoice_number"):
        errors.append("Missing invoice number")

    if not data.get("total_amount"):
        errors.append("Missing total amount")

    if not data.get("invoice_date"):
        errors.append("Missing invoice date")

    try:
        datetime.strptime(data["invoice_date"], "%Y-%m-%d")
    except:
        errors.append("Invalid date format")

    return errors

# ---------------- MAIN ---------------- #
def process_invoice(file_path):
    print("[PROCESSING]", file_path)

    if file_path.endswith(".pdf"):
        images = pdf_to_images(file_path)
        ocr_text = "\n".join([run_ocr_pipeline(img) for img in images])
    else:
        img = cv2.imread(file_path)
        ocr_text = run_ocr_pipeline(img)

    print("[LLM] Extracting...")
    data = extract_invoice_data(ocr_text)

    print("[NORMALIZING]")
    data = normalize_fields(data)

    print("[VALIDATING]")
    errors = validate_invoice(data)

    status = "Valid" if not errors else "Error: " + ", ".join(errors)

    return {
        "status": status,
        "data": data
    }
# ---------------- TEST ---------------- #
if __name__ == "__main__":
    result = process_invoice("invoice1.png")
    print(json.dumps(result, indent=2))
