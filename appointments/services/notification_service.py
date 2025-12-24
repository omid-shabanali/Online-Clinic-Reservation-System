def send_appointment_reminder(appointment):
    print(f"Reminder: Appointment with Dr.{appointment.doctor.user.username} at {appointment.slot.start_time}")

def send_generic(user, message: str):
    print(f"Notify {user.username}: {message}")
