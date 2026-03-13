from rest_framework.permissions import BasePermission


class IsDoctor(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.role == "doctor"
        )


class IsPatient(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.role == "patient"
        )


class IsOwnerDoctorAvailability(BasePermission):
    """
    Ensure doctors only manage their own availability.
    """

    def has_object_permission(self, request, view, obj):
        return obj.doctor_id == request.user.id

