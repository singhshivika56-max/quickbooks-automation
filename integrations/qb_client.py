import os
from quickbooks import QuickBooks
from intuitlib.client import AuthClient
from quickbooks.objects.invoice import Invoice

# Load QuickBooks credentials from environment variables
qb_client_id = os.getenv("QB_CLIENT_ID")
qb_client_secret = os.getenv("QB_CLIENT_SECRET")
qb_refresh_token = os.getenv("QB_REFRESH_TOKEN")
qb_company_id = os.getenv("QB_COMPANY_ID")
qb_environment = os.getenv("QB_ENVIRONMENT", "sandbox")
qb_redirect_uri = os.getenv("QB_REDIRECT_URI", "http://localhost:8000/callback")

if not all([qb_client_id, qb_client_secret, qb_refresh_token, qb_company_id]):
    raise ValueError(
        "Missing QuickBooks configuration. "
        "Please set QB_CLIENT_ID, QB_CLIENT_SECRET, QB_REFRESH_TOKEN, and QB_COMPANY_ID in .env"
    )

auth_client = AuthClient(
    client_id=qb_client_id,
    client_secret=qb_client_secret,
    environment=qb_environment,
    redirect_uri=qb_redirect_uri
)

qb = QuickBooks(
    auth_client=auth_client,
    refresh_token=qb_refresh_token,
    company_id=qb_company_id
)

def create_qb_invoice(data, qb):

    invoice = Invoice()

    invoice.DocNumber = data["invoice_number"]

    invoice.CustomerRef = {
        "value": "1"
    }

    amount = float(data["total_amount"].replace("$", ""))

    invoice.Line = [
        {
            "Amount": amount,
            "DetailType": "SalesItemLineDetail",
            "SalesItemLineDetail": {
                "Qty": 1,
                "UnitPrice": amount
            }
        }
    ]

    invoice.save(qb=qb)

    print("Invoice pushed to QuickBooks!")
