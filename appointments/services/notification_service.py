def send_appointment_reminder(appointment):
    """
    Sends a reminder notification to the patient about their upcoming appointment.
    Currently implemented as a simple console print.
    """
    patient_user = appointment.patient.user
    doctor_user = appointment.doctor.user
    slot_time = appointment.slot.start_time.strftime("%Y-%m-%d %H:%M")

    print(f"Reminder: {patient_user.username}, you have an appointment with Dr. {doctor_user.username} at {slot_time}.")