from django.contrib import admin
from .models import Department, Doctor, PatientProfile, AppointmentRequest

admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(PatientProfile)

@admin.register(AppointmentRequest)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'appointment_date', 'status')
    list_filter = ('status',)
    list_editable = ('status',)
