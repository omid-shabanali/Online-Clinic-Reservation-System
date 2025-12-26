from django.utils import timezone
import datetime

from django.test import TestCase
from django.contrib.auth.models import User
from appointments.models import Patient,Doctor,Appointment, TimeSlot
from .services.appointment_service import process_booking, cancel_booking



# ====== Test 3 ============
class CancelTest(TestCase):
    def test_cancel_booking_applies_late_fee(self):
        # Create doctor and slot less than 12 hours from now
        doctor = Doctor.objects.create(user=User.objects.create(username="doc"))
        start = timezone.now() + datetime.timedelta(hours=6)  # less than 12 hours
        end = start + datetime.timedelta(hours=1)
        slot = TimeSlot.objects.create(
            doctor=doctor,
            start_time=start,
            end_time=end,
            is_booked=True
        )

        # Create patient and confirmed appointment
        patient = Patient.objects.create(
            user=User.objects.create(username="omid"),
            email="omid@test.com"
        )
        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            slot=slot,
            status=Appointment.AppointmentStatus.CONFIRMED
        )

        # Cancel booking
        late_fee = cancel_booking(appointment.id, patient.id, reason="test")

        # Refresh slot from DB to get updated value


        # Verify late fee applied and slot freed
        self.assertTrue(late_fee)
        self.assertFalse(slot.is_booked)

