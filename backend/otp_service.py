import random
from datetime import datetime, timedelta, timezone
from backend.database import SessionLocal
from backend.models import OTPVerification
from backend.auth_files import create_access_token

# GENERATE OTP

def generate_otp(email: str):
    email = email.strip().lower()

    otp = str(random.randint(100000, 999999))
    expires_at = datetime.utcnow() + timedelta(minutes=5)  # NAIVE datetime

    db = SessionLocal()
    try:
        otp_entry = OTPVerification(
            email=email,
            otp_code=otp,
            expires_at=expires_at,
            is_used=False
        )

        db.add(otp_entry)
        db.commit()

        return {
            "message": "OTP generated successfully",
            "otp": otp  # remove this in production
        }

    finally:
        db.close()

# VERIFY OTP
def verify_otp(email: str, otp: str):
    db = SessionLocal()
    try:
        otp_entry = (
            db.query(OTPVerification)
            .filter(
                OTPVerification.email == email,
                OTPVerification.otp_code == otp,
                OTPVerification.is_used == False
            )
            .order_by(OTPVerification.id.desc())
            .first()
        )

        if not otp_entry:
            return {"status": "Invalid OTP"}

        if otp_entry.expires_at < datetime.utcnow():
            return {"status": "OTP Expired"}

        otp_entry.is_used = True
        db.commit()

        # CREATE TOKEN HERE
        token = create_access_token({"sub": email})

        return {
            "status": "verified",
            "access_token": token,
            "token_type": "bearer"
        }

    finally:
        db.close()
