import json
import os
import smtplib
from email.mime.text import MIMEText


SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)


def _send_email(to_email: str, subject: str, body: str) -> None:
    if not SMTP_USER or not SMTP_PASSWORD:
        raise ValueError("SMTP credentials not configured")
    
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = FROM_EMAIL
    msg["To"] = to_email

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.sendmail(FROM_EMAIL, [to_email], msg.as_string())


def _handle_signup_welcome(data: dict) -> None:
    subject = "Welcome to Mini Hospital Management System"
    body = f"Hi {data.get('name')},\n\nWelcome to the HMS as a {data.get('role')}.\n"
    _send_email(data["email"], subject, body)


def _handle_booking_confirmation(data: dict) -> None:
    subject = "Your appointment is confirmed"
    body = (
        f"Hi {data.get('patient_name')},\n\n"
        f"Your appointment with Dr. {data.get('doctor_name')} on {data.get('date')} "
        f"from {data.get('start_time')} to {data.get('end_time')} is confirmed.\n"
    )
    _send_email(data["patient_email"], subject, body)

    # Email to doctor
    subject_doc = "New appointment booked"
    body_doc = (
        f"Hi Dr. {data.get('doctor_name')},\n\n"
        f"You have a new appointment with {data.get('patient_name')} on {data.get('date')} "
        f"from {data.get('start_time')} to {data.get('end_time')}.\n"
    )
    _send_email(data["doctor_email"], subject_doc, body_doc)


def email_handler(event, context):
    """
    Lambda entrypoint. Expects JSON payload with:
    {
      "action": "SIGNUP_WELCOME" | "BOOKING_CONFIRMATION",
      "data": { ... }
    }
    """
    try:
        body = event.get("body")
        if isinstance(body, str):
            payload = json.loads(body or "{}")
        else:
            payload = body or {}

        action = payload.get("action")
        data = payload.get("data") or {}

        if action == "SIGNUP_WELCOME":
            _handle_signup_welcome(data)
        elif action == "BOOKING_CONFIRMATION":
            _handle_booking_confirmation(data)
        else:
            return {"statusCode": 400, "body": json.dumps({"error": "Unknown action"})}

        return {"statusCode": 200, "body": json.dumps({"ok": True})}
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }

