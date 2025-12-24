from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User



class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    consultation_fee = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.user.username

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    medical_license_number = models.CharField(max_length=30, unique=True)
    bio = models.TextField(blank=True)
    specialty = models.ForeignKey(Specialty, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.user.username

    def managesSchedule(self):
        return True

    def viewConfirmedAppointments(self):
        return self.appointment_set.filter(status='CONFIRMED')

class TimeSlot(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        return str(self.start_time)

    def lockSlot(self):
        if self.is_booked:
            raise ValueError("Slot already booked")
        self.is_booked = True
        self.save(update_fields=['is_booked'])

    def unlockSlot(self):
        self.is_booked = False
        self.save(update_fields=['is_booked'])

class Appointment(models.Model):
    class AppointmentStatus(models.TextChoices):
        PENDING = 'PENDING', 'PendingPayment'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    slot = models.OneToOneField(TimeSlot, on_delete=models.PROTECT)
    booking_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=10, choices=AppointmentStatus.choices, default=AppointmentStatus.PENDING)
    cancellation_reason = models.CharField(max_length=255, blank=True)
    late_fee_applied = models.BooleanField(default=False)

    def __str__(self):
        return str(self.id)

    def confirm(self):
        self.status = self.AppointmentStatus.CONFIRMED
        self.save(update_fields=['status'])

    def cancel(self, reason=""):
        self.status = self.AppointmentStatus.CANCELLED
        self.cancellation_reason = reason
        self.slot.unlockSlot()
        self.save(update_fields=['status', 'cancellation_reason'])

    def sendReminder(self):
        from .services.notification_service import send_appointment_reminder
        send_appointment_reminder(self)

    def applyLateFee(self):
        self.late_fee_applied = True
        self.save(update_fields=['late_fee_applied'])

    def finalizeRecord(self):
        self.status = self.AppointmentStatus.COMPLETED
        self.save(update_fields=['status'])

    def archive(self):
        pass



@receiver(post_save, sender=User)
def create_patient_profile(sender, instance, created, **kwargs):
    if created:
        # Only create Patient if user is not staff or superuser
        if not instance.is_staff and not instance.is_superuser:
            Patient.objects.create(user=instance)
