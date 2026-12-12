from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.core.validators

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Department',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('name',models.CharField(max_length=100,unique=True)),('floor',models.PositiveSmallIntegerField(default=1))]),
        migrations.CreateModel(name='Doctor',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('name',models.CharField(max_length=100)),('specialization',models.CharField(choices=[('Medicine','Medicine'),('Child','Child'),('Skin','Skin'),('Eye','Eye')],max_length=20)),('joining_date',models.DateField()),('consultation_fee',models.DecimalField(decimal_places=2,max_digits=8,validators=[django.core.validators.MinValueValidator(0)])),('is_available',models.BooleanField(default=True)),('department',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='doctors',to='clinic.department'))],options={'ordering':['id']}),
        migrations.CreateModel(name='PatientProfile',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('phone',models.CharField(max_length=16)),('address',models.TextField()),('user',models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,related_name='patient_profile',to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name='AppointmentRequest',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('appointment_date',models.DateField()),('problem',models.TextField()),('status',models.CharField(choices=[('Pending','Pending'),('Approved','Approved'),('Rejected','Rejected')],default='Pending',max_length=10)),('doctor',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='appointment_requests',to='clinic.doctor')),('patient',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='appointment_requests',to=settings.AUTH_USER_MODEL))],options={'ordering':['-appointment_date','-pk'],'constraints':[models.UniqueConstraint(fields=('patient','doctor','appointment_date'),name='unique_patient_doctor_date')]}),
    ]
