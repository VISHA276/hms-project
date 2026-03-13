import datetime
import os

from django.utils import timezone
from google.oauth2 import service_account
from googleapiclient.discovery import build

from .models import Booking


class GoogleCalendarClient:
    """
    Simple Google Calendar integration using a service account.

    For real production OAuth2 user consent, you'd store per-user credentials,
    but for this mini HMS we assume calendars are managed by a service account
    and mapped via environment variables.
    """

    def __init__(self) -> None:
        self.credentials_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE")
        self.doctor_calendar_id = os.getenv("GOOGLE_DOCTOR_CALENDAR_ID")
        self.patient_calendar_id = os.getenv("GOOGLE_PATIENT_CALENDAR_ID")
        self._service = self._build_service()

    def _build_service(self):
        if not self.credentials_file:
            return None
        scopes = ["https://www.googleapis.com/auth/calendar"]
        creds = service_account.Credentials.from_service_account_file(
            self.credentials_file, scopes=scopes
        )
        return build("calendar", "v3", credentials=creds)

    def _build_event_payload(self, booking: Booking, for_doctor: bool) -> dict:
        slot = booking.availability_slot
        date = slot.date
        start_dt = datetime.datetime.combine(date, slot.start_time, tzinfo=timezone.utc)
        end_dt = datetime.datetime.combine(date, slot.end_time, tzinfo=timezone.utc)

        if for_doctor:
            summary = f"Appointment with {booking.patient.name}"
        else:
            summary = f"Appointment with Dr. {booking.doctor.name}"

        return {
            "summary": summary,
            "description": "Hospital appointment",
            "start": {"dateTime": start_dt.isoformat()},
            "end": {"dateTime": end_dt.isoformat()},
        }

    def create_appointment_events(self, booking: Booking) -> None:
        if not self._service:
            return

        # Doctor event
        if self.doctor_calendar_id:
            self._service.events().insert(
                calendarId=self.doctor_calendar_id,
                body=self._build_event_payload(booking, for_doctor=True),
            ).execute()

        # Patient event
        if self.patient_calendar_id:
            self._service.events().insert(
                calendarId=self.patient_calendar_id,
                body=self._build_event_payload(booking, for_doctor=False),
            ).execute()

