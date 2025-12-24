from django.contrib import admin
from .models import Specialty, Patient, Doctor, TimeSlot, Appointment

@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name", "consultation_fee")
    search_fields = ("name",)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "date_of_birth", "address")
    search_fields = ("user__username", "phone_number")

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("user", "medical_license_number", "specialty")
    search_fields = ("user__username", "medical_license_number")
    list_filter = ("specialty",)

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("doctor", "start_time", "end_time", "is_booked")
    list_filter = ("doctor", "is_booked")
    ordering = ("start_time",)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "slot", "status", "booking_date", "late_fee_applied")
    list_filter = ("status", "doctor")
    search_fields = ("patient__user__username", "doctor__user__username")
    ordering = ("booking_date",)