from django.db import transaction
from django.utils import timezone
from appointments.models import Appointment, TimeSlot, Patient
from appointments.services.timeslot_service import lock_slot


from django.db import transaction
from django.utils import timezone
from appointments.models import Appointment, TimeSlot, Patient

def process_booking(slot_id: int, patient_id: int) -> Appointment:
    """
    Book a time slot for a patient:
    - Fail if slot is already booked
    - Fail if patient has overlapping confirmed appointment
    - Lock the slot (sets is_booked=True)
    - Create appointment in PENDING state
    - Return the appointment (still pending)
    """
    with transaction.atomic():
        slot = TimeSlot.objects.select_for_update().get(id=slot_id)

        if slot.is_booked:
            raise ValueError("This slot is already booked.")

        # Check for overlapping confirmed appointments for this patient
        overlapping = Appointment.objects.filter(
            patient_id=patient_id,
            status=Appointment.AppointmentStatus.CONFIRMED,
            slot__start_time__lt=slot.end_time,
            slot__end_time__gt=slot.start_time
        ).exists()

        if overlapping:
            raise ValueError("You already have an appointment that overlaps with this time slot.")

        # Lock the slot
        slot.lockSlot()

        patient = Patient.objects.get(id=patient_id)
        appointment = Appointment.objects.create(
            patient=patient,
            doctor=slot.doctor,
            slot=slot,
            status=Appointment.AppointmentStatus.PENDING  # Explicitly set
        )

        # Optionally send reminder even if pending
        appointment.sendReminder()

        return appointment





def cancel_booking(appointment_id: int, patient_id: int, reason: str = "") -> bool:
    with transaction.atomic():
        appointment = Appointment.objects.select_for_update().get(id=appointment_id)

        # Ownership check
        if appointment.patient.id != patient_id:
            raise PermissionError("You are not authorized to cancel this appointment.")

        # Status check
        if appointment.status == Appointment.AppointmentStatus.COMPLETED:
            raise ValueError("Completed appointments cannot be cancelled.")

        # Late fee logic
        hours_left = (appointment.slot.start_time - timezone.now()).total_seconds() / 3600
        if hours_left < 12:
            appointment.applyLateFee()

        # Use the model's cancel() method → this unlocks the slot correctly
        appointment.cancel(reason=reason)

        return appointment.late_fee_applied
