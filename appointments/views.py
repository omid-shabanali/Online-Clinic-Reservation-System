# appointments/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from appointments.models import TimeSlot, Patient, Doctor
from appointments.services.appointment_service import process_booking, cancel_booking

@login_required
def book_view(request):
    if request.method == 'POST':
        slot_id = int(request.POST['slot_id'])
        patient = Patient.objects.get(user=request.user)
        try:
            appt = process_booking(slot_id, patient.id)
            messages.success(request, "Booking Confirmed")
        except ValueError as e:
            messages.error(request, str(e))
        return redirect('appointments:book')

    # Search doctors and available slots (simplified according to Use Case)
    doctor_id = request.GET.get('doctor')
    if doctor_id:
        slots = TimeSlot.objects.filter(doctor_id=doctor_id, is_booked=False).order_by('start_time')
    else:
        slots = TimeSlot.objects.filter(is_booked=False).order_by('start_time')
    doctors = Doctor.objects.all()
    return render(request, 'appointments/book.html', {'slots': slots, 'doctors': doctors})

@login_required
def cancel_view(request, appointment_id):
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        appt = cancel_booking(appointment_id, reason)
        messages.info(request, f"Appointment cancelled. Late fee applied: {appt.late_fee_applied}")
        return redirect('appointments:book')
    return render(request, 'appointments/cancel.html', {'appointment_id': appointment_id})