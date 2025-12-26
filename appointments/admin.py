from django.contrib import admin
from .models import Patient, Doctor, Specialty, TimeSlot, Appointment, Secretary


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name", "consultation_fee")
    search_fields = ("name",)


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("user", "email", "phone_number", "date_of_birth")
    search_fields = ("user__username", "phone_number")


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("user", "medical_license_number", "specialty")
    search_fields = ("user__username", "medical_license_number")
    list_filter = ("specialty",)


@admin.register(Secretary)
class SecretaryAdmin(admin.ModelAdmin):
    list_display = ("user",)
    search_fields = ("user__username",)

    def has_add_permission(self, request):
        # Allow adding only if no Secretary exists
        if Secretary.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        # Prevent deleting Secretary to ensure exactly one instance exists
        return False


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("doctor", "start_time", "end_time", "is_booked")
    list_filter = ("doctor", "is_booked")
    search_fields = ("doctor__user__username",)
    ordering = ("start_time",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "slot", "status", "booking_date", "late_fee_applied")
    list_filter = ("status", "late_fee_applied", "doctor")
    search_fields = ("patient__user__username", "doctor__user__username")
    ordering = ("-booking_date",)