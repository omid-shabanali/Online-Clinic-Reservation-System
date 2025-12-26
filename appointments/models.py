from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    consultation_fee = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def save(self, *args, **kwargs):
        # Copy email into User automatically if provided
        if self.email and self.user.email != self.email:
            self.user.email = self.email
            self.user.save(update_fields=['email'])
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Patient: {self.user.username}"


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    medical_license_number = models.CharField(max_length=30, unique=True)
    bio = models.TextField(blank=True)
    specialty = models.ForeignKey(Specialty, on_delete=models.SET_NULL, null=True)

    def managesSchedule(self):
        """Return all timeslots managed by this doctor, ordered by start time."""
        return self.timeslot_set.all().order_by("start_time")

    def viewConfirmedAppointments(self):
        return self.appointment_set.filter(status=Appointment.AppointmentStatus.CONFIRMED)

    def __str__(self):
        return f"Dr. {self.user.username}"


class Secretary(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def save(self, *args, **kwargs):
        # Only one Secretary instance is allowed in the entire system
        if Secretary.objects.exists() and not self.pk:
            raise ValidationError("Only one Secretary instance is allowed.")
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Secretary: {self.user.username}"


class TimeSlot(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_booked = models.BooleanField(default=False)

    def lockSlot(self):
        if self.is_booked:
            raise ValueError("Slot already booked")
        self.is_booked = True
        self.save(update_fields=['is_booked'])

    def unlockSlot(self):
        if self.is_booked:
            self.is_booked = False
            self.save(update_fields=['is_booked'])

    def clean(self):
        if self.end_time and self.start_time and self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")

    def __str__(self):
        return f"{self.doctor} | {self.start_time.strftime('%Y-%m-%d %H:%M')}"


class Appointment(models.Model):
    class AppointmentStatus(models.TextChoices):
        PENDING = 'PENDING', 'PendingPayment'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT)
    booking_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(
        max_length=10,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.PENDING
    )
    cancellation_reason = models.CharField(max_length=255, blank=True)
    late_fee_applied = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['slot'],
                condition=models.Q(status__in=['PENDING', 'CONFIRMED']),
                name='unique_active_slot'
            )
        ]

    def confirm(self):
        if self.slot.is_booked:
            raise ValidationError("Slot already booked.")
        self.status = self.AppointmentStatus.CONFIRMED
        self.slot.is_booked = True
        self.slot.save(update_fields=['is_booked'])
        self.save(update_fields=['status'])

    def cancel(self, reason=""):
        self.status = self.AppointmentStatus.CANCELLED
        self.cancellation_reason = reason
        if self.slot.is_booked:
            self.slot.is_booked = False
            self.slot.save(update_fields=['is_booked'])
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
        if self.status == self.AppointmentStatus.CONFIRMED:
            self.finalizeRecord()
        elif self.status == self.AppointmentStatus.CANCELLED:
            self.save(update_fields=['status'])
        else:
            raise ValueError("Only confirmed or cancelled appointments can be archived.")

    def timeout(self, timeout_seconds=600):
        elapsed = (timezone.now() - self.booking_date).total_seconds()
        if self.status == self.AppointmentStatus.PENDING and elapsed > timeout_seconds:
            self.cancel(reason="Timeout expired")

    def __str__(self):
        return f"{self.patient.user.username} → {self.slot.start_time.strftime('%Y-%m-%d %H:%M')} ({self.status})"