from django.contrib import admin

from .models import User, DoctorAvailability, Booking


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["username", "name", "email", "role"]
    list_filter = ["role"]
    search_fields = ["username", "name", "email"]


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ["doctor", "date", "start_time", "end_time", "is_booked"]
    list_filter = ["is_booked", "date"]
    search_fields = ["doctor__name", "doctor__email"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["doctor", "patient", "availability_slot", "status", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["doctor__name", "patient__name"]
