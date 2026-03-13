"""
URL configuration for hms_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.views import (
    home,
    ui,
    SignupView,
    LoginView,
    LogoutView,
    DoctorAvailabilityViewSet,
    BookingViewSet,
    DoctorListView,
)

router = DefaultRouter()
router.register(r"availabilities", DoctorAvailabilityViewSet, basename="availability")
router.register(r"bookings", BookingViewSet, basename="booking")

urlpatterns = [
    path("", home, name="home"),
    path("ui/", ui, name="ui"),
    path("admin/", admin.site.urls),
    path("api/auth/signup/", SignupView.as_view(), name="signup"),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/logout/", LogoutView.as_view(), name="logout"),
    path("api/doctors/", DoctorListView.as_view(), name="doctor-list"),
    path("api/", include(router.urls)),

    # Common frontend-friendly aliases (no /api prefix)
    path("auth/signup/", SignupView.as_view(), name="signup-alias"),
    path("auth/login/", LoginView.as_view(), name="login-alias"),
    path("auth/logout/", LogoutView.as_view(), name="logout-alias"),
    path("doctors/", DoctorListView.as_view(), name="doctor-list-alias"),
    path("", include(router.urls)),
]
