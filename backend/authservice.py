from backend.database import get_connection
from backend.otp_service import generate_otp
from backend.email_service import send_email
import hashlib

def register_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    try:
        cursor.execute("""
            INSERT INTO users (email, password_hash)
            VALUES (%s, %s)
        """, (email, password_hash))

        conn.commit()

        otp = generate_otp(email)
        send_email(email, otp)

        return "OTP sent to email"

    except Exception as e:
        return str(e)

    finally:
        cursor.close()
        conn.close()
