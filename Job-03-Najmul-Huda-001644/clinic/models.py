from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    floor = models.PositiveSmallIntegerField(default=1)
    def __str__(self): return self.name

class AvailableDoctorManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)

class Doctor(models.Model):
    SPECIALIZATIONS = [(x,x) for x in ('Medicine','Child','Skin','Eye')]
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department,on_delete=models.PROTECT,related_name='doctors')
    specialization = models.CharField(max_length=20,choices=SPECIALIZATIONS)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8,decimal_places=2,validators=[MinValueValidator(0)])
    is_available = models.BooleanField(default=True)
    objects = models.Manager()
    available = AvailableDoctorManager()
    class Meta:
        ordering = ['id']
    def __str__(self): return self.name

class PatientProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='patient_profile')
    phone = models.CharField(max_length=16)
    address = models.TextField()
    def __str__(self): return self.user.username

class AppointmentRequest(models.Model):
    class Status(models.TextChoices):
        PENDING='Pending','Pending'
        APPROVED='Approved','Approved'
        REJECTED='Rejected','Rejected'
    patient = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='appointment_requests')
    doctor = models.ForeignKey(Doctor,on_delete=models.CASCADE,related_name='appointment_requests')
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10,choices=Status.choices,default=Status.PENDING)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['patient','doctor','appointment_date'],name='unique_patient_doctor_date')]
        ordering = ['-appointment_date','-pk']
    def __str__(self): return f'{self.patient} / {self.doctor} / {self.appointment_date}'


    def save(self, *args, **kwargs):
        from django.core.mail import send_mail
        from django.db import transaction
        old = type(self).objects.filter(pk=self.pk).values_list('status', flat=True).first() if self.pk else None
        super().save(*args, **kwargs)
        if (old != self.status and self.status in ('Approved', 'Rejected')
                and self.patient.email and (kwargs.get('update_fields') is None or 'status' in kwargs['update_fields'])):
            email = self.patient.email
            message = f'Your appointment with {self.doctor.name} on {self.appointment_date} was {self.status.lower()}.'
            transaction.on_commit(lambda: send_mail('Clinic appointment update', message,
                settings.DEFAULT_FROM_EMAIL, [email]), robust=True)
