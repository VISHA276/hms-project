from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Roles(models.TextChoices):
        DOCTOR = "doctor", "Doctor"
        PATIENT = "patient", "Patient"

    username = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Roles.choices)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "name", "role"]

    def __str__(self) -> str:
        return f"{self.name} ({self.role})"


class DoctorAvailability(models.Model):
    doctor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="availabilities"
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        ordering = ["date", "start_time"]
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time")
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.doctor.name} - {self.date} {self.start_time}-{self.end_time}"


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    doctor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="doctor_bookings"
    )
    patient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="patient_bookings"
    )
    availability_slot = models.OneToOneField(
        DoctorAvailability,
        on_delete=models.PROTECT,
        related_name="booking",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.CONFIRMED
    )
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"{self.patient.name} with {self.doctor.name} on {self.availability_slot.date}"
