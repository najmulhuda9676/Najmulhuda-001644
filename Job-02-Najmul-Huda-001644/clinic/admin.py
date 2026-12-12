from django.contrib import admin
from .models import Department, Doctor, PatientProfile, AppointmentRequest
admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(PatientProfile)
admin.site.register(AppointmentRequest)
