from fastapi import APIRouter
from backend.otp_service import generate_otp, verify_otp

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/send-otp")
def send_otp(email: str):
    return generate_otp(email)


@router.post("/verify-otp")
def verify_user_otp(email: str, otp: str):
    return verify_otp(email, otp)
