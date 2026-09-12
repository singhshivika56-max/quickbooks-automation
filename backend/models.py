from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from backend.database import Base

class OTPVerification(Base):
    __tablename__ = "otp_verification"

    id = Column(Integer, primary_key=True)
    email = Column(String)
    otp_code = Column(String)
    expires_at = Column(DateTime)
    is_used = Column(Boolean, default=False)


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    client = Column(String)
    vendor = Column(String)
    invoice_number = Column(String)
    issue_date = Column(String)
    total_amount = Column(Float)
