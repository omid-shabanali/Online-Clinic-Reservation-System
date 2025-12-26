from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import TimeSlot, Doctor, Appointment, Patient
from appointments.services.appointment_service import process_booking, cancel_booking
from django.db import IntegrityError, transaction

# appointments/views.py

def book_view(request):
    """
    Display all slots and handle booking requests.
    """
    # Show custom page for unauthenticated users
    if not request.user.is_authenticated:
        return render(request, "appointments/login_required.html")

    if request.method == 'POST' and 'slot_id' in request.POST:
        is_patient = hasattr(request.user, "patient")
        is_doctor = hasattr(request.user, "doctor")
        is_secretary = hasattr(request.user, "secretary")

        # Only patients can book appointments
        if not is_patient or is_doctor or is_secretary:
            messages.error(request, "Only patients can book appointments.")
            return redirect('appointments:book')

        patient = request.user.patient
        slot_id = int(request.POST['slot_id'])

        try:
            with transaction.atomic():
                slot = TimeSlot.objects.select_for_update().get(id=slot_id)
                if slot.is_booked:
                    messages.error(request, "This slot is already booked.")
                else:
                    process_booking(slot_id, patient.id)
                    messages.success(request, "Booking confirmed.")
        except TimeSlot.DoesNotExist:
            messages.error(request, "Selected slot does not exist.")
        except IntegrityError:
            messages.error(request, "This slot has already been booked.")
        except ValueError as e:
            messages.error(request, str(e))
        return redirect('appointments:book')

    doctor_id = request.GET.get('doctor')
    if doctor_id:
        slots_qs = TimeSlot.objects.filter(doctor_id=doctor_id).order_by('start_time')
    else:
        slots_qs = TimeSlot.objects.all().order_by('start_time')

    slots_qs = slots_qs.select_related('doctor', 'doctor__user')
    doctors = Doctor.objects.select_related('user').all()

    is_patient = hasattr(request.user, "patient")
    my_map = {}
    if is_patient:
        my_appts = (
            Appointment.objects
            .filter(
                patient=request.user.patient,
                status__in=[
                    Appointment.AppointmentStatus.CONFIRMED,
                    Appointment.AppointmentStatus.PENDING,
                ]
            )
            .select_related("slot")
        )
        my_map = {a.slot_id: a.id for a in my_appts}

    slot_items = []
    for s in slots_qs:
        slot_items.append({
            "slot": s,
            "slot_id": s.id,
            "doctor": s.doctor,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "is_booked": s.is_booked,
            "booked_by_me": s.id in my_map,
            "my_appointment_id": my_map.get(s.id),
        })

    return render(
        request,
        "appointments/book.html",
        {
            "doctors": doctors,
            "slot_items": slot_items,
            "is_patient": is_patient,
        },
    )


@login_required(login_url='/login-required/')
def cancel_view(request, appointment_id):
    if request.method == 'POST':
        is_patient = hasattr(request.user, "patient")
        is_doctor = hasattr(request.user, "doctor")
        is_secretary = hasattr(request.user, "secretary")

        # Patients and secretaries can cancel, doctors cannot
        if (not is_patient and not is_secretary) or is_doctor:
            messages.error(request, "Only patients or secretaries can cancel appointments.")
            return redirect('appointments:book')

        if is_secretary:
            # Secretary must specify the target patient
            patient_id = int(request.POST.get("patient_id"))
            patient = Patient.objects.get(id=patient_id)
            reason = request.POST.get("reason", "Cancelled by secretary")
        else:
            patient = request.user.patient
            reason = request.POST.get("reason", "Cancelled by patient")

        try:
            late_fee_applied = cancel_booking(appointment_id, patient.id, reason)

            # Ensure consistency between is_booked flag and appointment records
            appt = Appointment.objects.get(id=appointment_id)
            slot = appt.slot
            active_exists = Appointment.objects.filter(
                slot=slot,
                status__in=[
                    Appointment.AppointmentStatus.CONFIRMED,
                    Appointment.AppointmentStatus.PENDING,
                ]
            ).exists()
            if not active_exists and slot.is_booked:
                slot.is_booked = False
                slot.save(update_fields=['is_booked'])

            if late_fee_applied:
                messages.success(request, "Appointment cancelled. A late fee was applied.")
            else:
                messages.success(request, "Appointment cancelled successfully.")
        except PermissionError as e:
            messages.error(request, str(e))
        except Appointment.DoesNotExist:
            messages.error(request, "Appointment not found.")
        return redirect('appointments:book')

    messages.error(request, "Invalid request method for cancellation.")
    return redirect('appointments:book')


def login_required_view(request):
    """
    Custom page shown when unauthenticated users try to access protected views.
    """
    return render(request, "appointments/login_required.html")