import os

import requests

from .models import Booking, User


class EmailNotificationClient:
    """
    Thin HTTP client around the serverless email Lambda endpoint.
    """

    def __init__(self) -> None:
        self.base_url = os.getenv("EMAIL_LAMBDA_URL", "http://localhost:3000/email")

    def _post(self, payload: dict) -> None:
        try:
            requests.post(self.base_url, json=payload, timeout=5)
        except requests.RequestException:
            # In a real app you might log or retry; here we fail silently.
            pass

    def send_signup_welcome(self, user: User) -> None:
        self._post(
            {
                "action": "SIGNUP_WELCOME",
                "data": {
                    "email": user.email,
                    "name": user.name,
                    "role": user.role,
                },
            }
        )

    def send_booking_confirmation(self, booking: Booking) -> None:
        slot = booking.availability_slot
        self._post(
            {
                "action": "BOOKING_CONFIRMATION",
                "data": {
                    "doctor_email": booking.doctor.email,
                    "doctor_name": booking.doctor.name,
                    "patient_email": booking.patient.email,
                    "patient_name": booking.patient.name,
                    "date": str(slot.date),
                    "start_time": str(slot.start_time),
                    "end_time": str(slot.end_time),
                },
            }
        )

