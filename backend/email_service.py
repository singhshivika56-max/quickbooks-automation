import os
import smtplib
from email.mime.text import MIMEText

def send_email(receiver_email, otp):
    sender_email = os.getenv("SMTP_EMAIL", "your_email@gmail.com")
    sender_password = os.getenv("SMTP_APP_PASSWORD", "your_app_password")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    msg = MIMEText(f"Your OTP is: {otp}")
    msg["Subject"] = "Email Verification OTP"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(sender_email, sender_password)
    server.send_message(msg)
    server.quit()
