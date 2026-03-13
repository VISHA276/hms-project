import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_backend.settings')
django.setup()

from core.models import User, DoctorAvailability, Booking
from datetime import datetime, timedelta

# Create sample doctors
print("Creating doctors...")
doc1, created = User.objects.get_or_create(
    username='dr_smith', 
    defaults={'email': 'smith@hospital.com', 'name': 'Dr. Smith', 'role': 'doctor'}
)
if created:
    doc1.set_password('password123')
    doc1.save()

doc2, created = User.objects.get_or_create(
    username='dr_jones',
    defaults={'email': 'jones@hospital.com', 'name': 'Dr. Jones', 'role': 'doctor'}
)
if created:
    doc2.set_password('password123')
    doc2.save()

# Create sample patients
print("Creating patients...")
pat1, created = User.objects.get_or_create(
    username='patient_john',
    defaults={'email': 'john@email.com', 'name': 'John Doe', 'role': 'patient'}
)
if created:
    pat1.set_password('password123')
    pat1.save()

pat2, created = User.objects.get_or_create(
    username='patient_jane',
    defaults={'email': 'jane@email.com', 'name': 'Jane Smith', 'role': 'patient'}
)
if created:
    pat2.set_password('password123')
    pat2.save()

# Create sample availability slots
print("Creating availability slots...")
today = datetime.now().date()
for i in range(5):
    date = today + timedelta(days=i)
    DoctorAvailability.objects.get_or_create(
        doctor=doc1, date=date, start_time='09:00:00',
        defaults={'end_time': '10:00:00', 'is_booked': False}
    )
    DoctorAvailability.objects.get_or_create(
        doctor=doc1, date=date, start_time='14:00:00',
        defaults={'end_time': '15:00:00', 'is_booked': False}
    )
    DoctorAvailability.objects.get_or_create(
        doctor=doc2, date=date, start_time='10:00:00',
        defaults={'end_time': '11:00:00', 'is_booked': False}
    )
    DoctorAvailability.objects.get_or_create(
        doctor=doc2, date=date, start_time='15:00:00',
        defaults={'end_time': '16:00:00', 'is_booked': False}
    )

print("✅ Sample data created successfully!")
print(f"✅ Doctors: {User.objects.filter(role='doctor').count()}")
print(f"✅ Patients: {User.objects.filter(role='patient').count()}")
print(f"✅ Availability Slots: {DoctorAvailability.objects.count()}")
print("\n📝 Test Credentials:")
print("Doctor: dr_smith / password123")
print("Doctor: dr_jones / password123")
print("Patient: patient_john / password123")
print("Patient: patient_jane / password123")
