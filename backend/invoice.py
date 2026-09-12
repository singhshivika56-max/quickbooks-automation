from fastapi import APIRouter, UploadFile, File, Depends, Form
from invoice_engine.invoice_engine import process_invoice
from backend.models import Invoice
from backend.database import SessionLocal
from backend.auth_files import verify_token
import shutil
import os

router = APIRouter()

@router.post("/upload-invoice")
async def upload_invoice(
    file: UploadFile = File(...),
    client: str = Form(...), 
    user=Depends(verify_token)):

    try:
        temp_path = f"temp_{file.filename}"

        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Process invoice
        result = process_invoice(temp_path, client)

        # Save to DB
        db = SessionLocal()
        result.pop("status", None)
        amount = result.get("total_amount")

        if amount:
            amount = amount.replace("$", "").replace(",", "")
            result["total_amount"] = float(amount)
        invoice = Invoice(**result)
        db.add(invoice)
        db.commit()
        db.refresh(invoice) 
        db.close()
        os.remove(temp_path)
        

        return {"invoice_id": invoice.id,
      "invoice_number": invoice.invoice_number,
      "total_amount": invoice.total_amount,
      "issue_date": invoice.issue_date,
      "client": invoice.client}
    

    except Exception as e:
        return {"error": str(e)}
    
@router.get("/invoices")
def get_invoices(user=Depends(verify_token)):
    db = SessionLocal()
    invoices = db.query(Invoice).all()
    db.close()
    return invoices
