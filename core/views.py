from django.contrib.auth import login, logout
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import render
from rest_framework import generics, status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import DoctorAvailability, Booking
from .permissions import IsDoctor, IsPatient
from .serializers import (
    UserSerializer,
    LoginSerializer,
    DoctorAvailabilitySerializer,
    BookingSerializer,
)
from .services import BookingService
from .tasks import EmailNotificationClient

User = get_user_model()


def home(request):
    """
    Simple landing endpoint so visiting http://127.0.0.1:8000/ doesn't 404.
    This backend is API-first; the frontend runs separately.
    """
    return JsonResponse(
        {
            "message": "HMS Backend is running",
            "docs": {
                "doctors": ["/api/doctors/", "/doctors/"],
                "signup": ["/api/auth/signup/", "/auth/signup/"],
                "login": ["/api/auth/login/", "/auth/login/"],
                "logout": ["/api/auth/logout/", "/auth/logout/"],
            },
        }
    )


def ui(request):
    """
    Simple HTML frontend served by Django (for demo/testing).
    """
    return render(request, "index.html")


class SignupView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        # Send welcome email via Lambda
        EmailNotificationClient().send_signup_welcome(user)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        login(request, user)
        return Response(UserSerializer(user).data)


class LogoutView(generics.GenericAPIView):
    def post(self, request, *args, **kwargs):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class DoctorAvailabilityViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        user = self.request.user
        if user and user.is_authenticated and user.role == "doctor":
            return DoctorAvailability.objects.filter(doctor=user)
        return DoctorAvailability.objects.filter(is_booked=False).order_by("date", "start_time")

    def get_permissions(self):
        # Allow anyone to list/retrieve, but only doctors can create/update/delete
        if self.action in ["list", "retrieve", "list_available_for_doctor"]:
            return [AllowAny()]
        return [IsDoctor()]

    def perform_create(self, serializer):
        serializer.save(doctor=self.request.user)

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def list_available_for_doctor(self, request):
        doctor_id = request.query_params.get("doctor_id")
        qs = DoctorAvailability.objects.filter(
            doctor_id=doctor_id, is_booked=False
        ).order_by("date", "start_time")
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class BookingViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = BookingSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        user = self.request.user
        if not user or not user.is_authenticated:
            return Booking.objects.none()
        if user.role == "doctor":
            return Booking.objects.filter(doctor=user).select_related(
                "availability_slot", "patient"
            )
        return Booking.objects.filter(patient=user).select_related(
            "availability_slot", "doctor"
        )

    def get_permissions(self):
        if self.action == "create":
            return [IsPatient()]
        return [AllowAny()]

    def create(self, request, *args, **kwargs):
        patient = request.user
        availability_id = request.data.get("availability_slot")

        try:
            availability = DoctorAvailability.objects.select_related("doctor").get(
                id=availability_id, is_booked=False
            )
        except DoctorAvailability.DoesNotExist:
            return Response(
                {"detail": "Invalid or already booked slot"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            booking = BookingService.create_booking(
                doctor=availability.doctor,
                patient=patient,
                availability_id=availability.id,
            )
        except ValueError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(booking)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class DoctorListView(generics.ListAPIView):
    """
    List all doctors so patients can browse.
    """

    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return User.objects.filter(role="doctor").order_by("name")

