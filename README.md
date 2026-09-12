# AI Invoice Automation System

**Developer:** Shivika  
**Development Time:** 16 days

## 📋 Project Overview

A comprehensive invoice automation system that processes invoice images/PDFs, extracts key information using advanced OCR and LLM techniques, validates data, detects duplicates, and seamlessly integrates with QuickBooks to create invoices automatically.

### Key Workflow

```
Invoice Image/PDF
       ↓
   OCR Processing (Tesseract + PaddleOCR)
       ↓
   LLM Extraction (Gemini API)
       ↓
   Data Normalization & Validation
       ↓
   Duplicate Detection
       ↓
   FastAPI Backend (Database Storage)
       ↓
   QuickBooks API Integration
       ↓
   Invoice Created in QB
```

---

## ✨ Features

- **Multi-Format OCR**: Tesseract + PaddleOCR for accurate text extraction
- **LLM-Powered Extraction**: Google Gemini API for intelligent invoice parsing
- **Client-Specific Rules**: Support for multiple invoice formats (clientA, clientB)
- **Data Validation**: Comprehensive validation of invoice data
- **Duplicate Detection**: Prevents processing of already-seen invoices
- **FastAPI Backend**: RESTful API for invoice management
- **PostgreSQL Database**: Persistent storage of invoice data
- **QuickBooks Integration**: Direct invoice creation in QB sandbox
- **Authentication**: JWT + OTP-based authentication
- **Email Service**: OTP delivery via SMTP
- **Streamlit Frontend**: User-friendly invoice upload interface

---

## 🛠️ Technologies Used

| Component | Technology |
|-----------|-----------|
| **Frontend** | Streamlit |
| **Backend** | FastAPI |
| **OCR** | Tesseract, PaddleOCR |
| **LLM** | Google Generative AI (Gemini 1.5 Flash) |
| **Database** | PostgreSQL + SQLAlchemy |
| **Authentication** | JWT + OTP (jose) |
| **Email** | SMTP (Gmail) |
| **QuickBooks** | Intuit QuickBooks API |
| **Image Processing** | OpenCV, PIL, PyMuPDF |
| **Date Parsing** | python-dateutil |

---

## 📁 Project Structure

```
quickbooks-automation/
│
├── README.md                  # This file
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
├── .env.example              # Environment variables template
│
├── frontend/
│   ├── __init__.py
│   └── app.py               # Streamlit UI
│
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── auth.py              # Authentication routes
│   ├── auth_files.py        # JWT token utilities
│   ├── authservice.py       # User registration
│   ├── invoice.py           # Invoice routes
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database configuration
│   ├── otp_service.py       # OTP generation/verification
│   └── email_service.py     # Email sending
│
├── invoice_engine/
│   ├── __init__.py
│   ├── invoice_engine.py        # Regex-based extraction
│   └── invoice_engine_llm.py    # LLM-based extraction
│
├── integrations/
│   ├── __init__.py
│   └── qb_client.py         # QuickBooks API client
│
├── scripts/
│   ├── __init__.py
│   └── init_db.py           # Database initialization
│
├── samples/
│   └── invoice1.png         # Sample invoice (optional)
│
└── data/
    └── .gitkeep            # Directory for runtime data
```

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8+
- PostgreSQL installed and running
- Tesseract-OCR installed
- Virtual environment tool (venv or conda)

### 1. Clone and Setup

```bash
# Navigate to project directory
cd quickbooks-automation

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy template to .env
cp .env.example .env

# Edit .env with your credentials
# Use your favorite editor (VS Code, nano, etc.)
```

### 4. Environment Variables Setup

Edit `.env` with the following:

#### Gemini API
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create API key
3. Set `GEMINI_API_KEY=your_key`

#### QuickBooks Configuration
1. Go to [QuickBooks Developer](https://developer.intuit.com)
2. Create an app in sandbox
3. Get credentials:
   - `QB_CLIENT_ID=`
   - `QB_CLIENT_SECRET=`
   - `QB_REFRESH_TOKEN=` (obtained after OAuth flow)
   - `QB_COMPANY_ID=` (Realm ID)
4. Set `QB_ENVIRONMENT=sandbox` (for testing)

#### Database
```env
DATABASE_URL=postgresql://user:password@localhost:5432/invoice_db
```

#### JWT Secret
Generate a secure secret:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```
Set as `JWT_SECRET_KEY=`

#### Email (Gmail)
1. Enable 2FA on Gmail
2. Create App Password
3. Set:
   - `SMTP_EMAIL=your_email@gmail.com`
   - `SMTP_APP_PASSWORD=your_app_password`

#### Tesseract
Install from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
Set path:
```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 5. Initialize Database

```bash
python scripts/init_db.py
```

---

## 🏃 Running the Application

### Option 1: Streamlit Frontend Only

```bash
streamlit run frontend/app.py
```

Access at: `http://localhost:8501`

### Option 2: FastAPI Backend Only

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API Docs at: `http://localhost:8000/docs`

### Option 3: Both Frontend + Backend

Terminal 1 (Backend):
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 (Frontend):
```bash
streamlit run frontend/app.py
```

---

## 📚 API Endpoints

### Authentication

**Send OTP:**
```bash
POST /auth/send-otp
Parameter: email (string)
```

**Verify OTP:**
```bash
POST /auth/verify-otp
Parameters: email, otp
Returns: JWT access_token
```

### Invoice Management

**Upload & Process Invoice:**
```bash
POST /upload-invoice
Headers: Authorization: Bearer <token>
Form Data: file (image), client (clientA/clientB)
Returns: invoice_id, invoice_number, total_amount, issue_date
```

**Get All Invoices:**
```bash
GET /invoices
Headers: Authorization: Bearer <token>
Returns: List of Invoice objects
```

---

## 🔐 Security Notes

⚠️ **CRITICAL: Never commit credentials**

- `.env` file is in `.gitignore` - always use `.env.example` as template
- All secrets are loaded from environment variables using `os.getenv()`
- In production:
  - Use strong JWT_SECRET_KEY (minimum 32 characters)
  - Store secrets in secure vault (AWS Secrets Manager, Azure Key Vault)
  - Use environment-specific configurations
  - Enable HTTPS for all API calls
  - Implement rate limiting
  - Use OAuth 2.0 for QB integration

### Credentials NOT in Repository

The following files/secrets are properly ignored:
- `CLIENT ID.txt` (QuickBooks credentials)
- `seen_invoices.json` (runtime state)
- `credentials.json`, `token.json` (OAuth files)
- `.env` (actual secrets)
- `temp_*` files (temporary processing)

---

## 📖 Example Workflow

### 1. User Uploads Invoice

```bash
curl -X POST "http://localhost:8000/upload-invoice" \
  -H "Authorization: Bearer your_jwt_token" \
  -F "file=@invoice.png" \
  -F "client=clientA"
```

### 2. OCR Processing

- Image deskewed and preprocessed
- Tesseract extracts text
- PaddleOCR validates extraction
- Text combined for higher accuracy

### 3. Data Extraction

- Regex patterns extract: invoice_number, total_amount, issue_date
- LLM alternative: Gemini API for intelligent parsing
- Line items extracted and normalized

### 4. Validation & Deduplication

- Required fields validated
- Date format normalized to YYYY-MM-DD
- Checks against `seen_invoices.json` for duplicates
- Status: "Valid" or "Error: [reasons]"

### 5. Database Storage

- Valid invoices saved to PostgreSQL
- Records: invoice_number, vendor, total_amount, client, issue_date

### 6. QuickBooks Integration

- If status is "Valid", invoice pushed to QB
- QB API creates invoice in sandbox
- Status: "Invoice pushed to QuickBooks!"

---

## 🧪 Testing

### Test with Sample Invoice

```bash
# From project root
python -c "
from invoice_engine.invoice_engine_llm import process_invoice
result = process_invoice('samples/invoice1.png')
print(result)
"
```

### Test Backend API

```bash
# Health check
curl http://localhost:8000/

# Generate OTP
curl -X POST "http://localhost:8000/auth/send-otp?email=test@example.com"
```

---

## 📝 Development Notes

### Adding New Client Format

Edit `invoice_engine/invoice_engine.py`:

```python
client_rules = {
    "clientC": {
        "invoice": r"your_regex_pattern",
        "total": r"your_total_pattern",
        "date": r"your_date_pattern"
    }
}
```

### Switching OCR Engines

- **Regex-based**: Use `invoice_engine.py` (fast, client-specific)
- **LLM-based**: Use `invoice_engine_llm.py` (accurate, handles any format)

### Database Models

Add new models in `backend/models.py`:

```python
class YourModel(Base):
    __tablename__ = "your_table"
    id = Column(Integer, primary_key=True)
    # Add columns here
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `GEMINI_API_KEY not set` | Set in `.env`: `GEMINI_API_KEY=your_key` |
| `QB_CLIENT_ID missing` | Set all QB_* variables in `.env` |
| `PostgreSQL connection error` | Ensure DB is running: `psql postgres://user:password@localhost/invoice_db` |
| `Tesseract not found` | Install Tesseract and set `TESSERACT_CMD` in `.env` |
| `JWT token invalid` | Generate new token with `/auth/verify-otp` |
| `OTP expired` | Resend with `/auth/send-otp` (5-minute expiry) |

---

## 📄 License

This project is provided as-is for educational and business automation purposes.

---

## 📞 Support

For issues or questions, review the API documentation at `/docs` (FastAPI) or check logs during development.

---

**Last Updated:** 2026-09-13  
**Status:** Production-Ready
