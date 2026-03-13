from django.db import transaction

from .models import DoctorAvailability, Booking, User
from .google_calendar import GoogleCalendarClient
from .tasks import EmailNotificationClient


class BookingService:
    """
    Encapsulate booking logic with transaction and race-condition safety.
    """

    @staticmethod
    @transaction.atomic
    def create_booking(*, doctor: User, patient: User, availability_id: int) -> Booking:
        # Lock the availability row to prevent race conditions
        slot = (
            DoctorAvailability.objects.select_for_update()
            .select_related("doctor")
            .get(id=availability_id, doctor=doctor)
        )

        if slot.is_booked:
            raise ValueError("Slot already booked")

        # Mark as booked and create booking
        slot.is_booked = True
        slot.save(update_fields=["is_booked"])

        booking = Booking.objects.create(
            doctor=doctor,
            patient=patient,
            availability_slot=slot,
        )

        # Trigger side effects (Google Calendar + email)
        BookingService._create_calendar_events(booking)
        BookingService._send_email_notifications(booking)

        return booking

    @staticmethod
    def _create_calendar_events(booking: Booking) -> None:
        client = GoogleCalendarClient()
        client.create_appointment_events(booking)

    @staticmethod
    def _send_email_notifications(booking: Booking) -> None:
        EmailNotificationClient().send_booking_confirmation(booking)

