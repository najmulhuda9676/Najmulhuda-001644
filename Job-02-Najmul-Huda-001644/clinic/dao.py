from django.db import transaction
from .models import AppointmentRequest

class AppointmentDAO:
    @staticmethod
    def create(patient, **data):
        return AppointmentRequest.objects.create(patient=patient, **data)
    @staticmethod
    def get(pk):
        return AppointmentRequest.objects.get(pk=pk)
    @staticmethod
    def list_for(patient):
        return AppointmentRequest.objects.filter(patient=patient).select_related('doctor')
    @staticmethod
    @transaction.atomic
    def update_status(pk, status):
        if status not in (AppointmentRequest.Status.APPROVED, AppointmentRequest.Status.REJECTED):
            raise ValueError('Invalid decision')
        appointment=AppointmentRequest.objects.select_for_update().get(pk=pk)
        appointment.status=status
        appointment.save(update_fields=['status'])
        return appointment
    @staticmethod
    def delete(pk):
        return AppointmentRequest.objects.filter(pk=pk).delete()
