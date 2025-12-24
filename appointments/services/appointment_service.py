from .timeslot_service import lock_slot
from django.db import transaction
from django.utils import timezone
from appointments.models import Appointment, TimeSlot, Patient

def process_booking(slot_id: int, patient_id: int):
    # According to Sequence: lockSlot → create → confirm
    with transaction.atomic():
        slot = TimeSlot.objects.select_for_update().get(id=slot_id)
        if slot.is_booked:
            raise ValueError("Slot already booked")

        lock_slot(slot=slot)

        patient = Patient.objects.get(id=patient_id)
        appt = Appointment.objects.create(patient=patient, doctor=slot.doctor, slot=slot)

        appt.confirm()
        appt.sendReminder()  # According to extend in Use Case

        return appt

def cancel_booking(appointment_id: int, reason: str = ""):
    appt = Appointment.objects.get(id=appointment_id)
    # Apply late cancellation fee if less than 12 hours remain before start
    hours_left = (appt.slot.start_time - timezone.now()).total_seconds() / 3600
    if hours_left < 12:
        appt.applyLateFee()
    appt.cancel(reason=reason)
    return appt