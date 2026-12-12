import re
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Doctor, PatientProfile, AppointmentRequest

class PhoneField(forms.CharField):
    def clean(self, value):
        value = super().clean(value)
        value = re.sub(r'[ -]', '', value)
        if not re.fullmatch(r'(?:\+880|0)1[3-9]\d{8}', value):
            raise ValidationError('Enter a valid Bangladesh mobile number.')
        return value

class DateWidget(forms.DateInput):
    input_type = 'date'
    def __init__(self, earliest=None, attrs=None):
        options = {'class':'form-control'}
        if earliest: options['min'] = earliest.isoformat()
        options.update(attrs or {})
        super().__init__(attrs=options,format='%Y-%m-%d')

class BootstrapMixin:
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            w=field.widget
            w.attrs['class']='form-check-input' if isinstance(w,forms.CheckboxInput) else ('form-select' if isinstance(w,forms.Select) else 'form-control')

class RegistrationForm(BootstrapMixin,forms.Form):
    username = forms.CharField(max_length=150, validators=[User._meta.get_field('username').validators[0]])
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    phone = PhoneField(max_length=20)
    address = forms.CharField(max_length=500,widget=forms.Textarea(attrs={'rows':3}))
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['username'].label='Choose a username'
        self.fields['username'].help_text='Must be unique.'
        self.fields['phone'].help_text='Example: 01712345678'
        self.fields['phone'].widget.attrs['placeholder']='01XXXXXXXXX'
        self.fields['address'].initial='Dhaka'
    def clean_username(self):
        username=self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists(): raise ValidationError('Username already exists.')
        return username
    def clean(self):
        data=super().clean()
        p=data.get('password1')
        if p and data.get('password2') and p!=data['password2']:
            self.add_error('password2','Passwords do not match.')
        if p:
            try: validate_password(p, User(username=data.get('username',''),email=data.get('email','')))
            except ValidationError as e: self.add_error('password1',e)
        return data
    @transaction.atomic
    def save(self, active=True):
        d=self.cleaned_data
        user=User.objects.create_user(username=d['username'],email=d['email'],password=d['password1'],is_active=active)
        PatientProfile.objects.create(user=user,phone=d['phone'],address=d['address'])
        return user

class ProfileForm(BootstrapMixin,forms.ModelForm):
    phone=PhoneField(max_length=20)
    class Meta:
        model=PatientProfile
        fields=['phone','address']

class DoctorForm(BootstrapMixin,forms.ModelForm):
    class Meta:
        model=Doctor
        fields=['name','department','specialization','joining_date','consultation_fee','is_available']
        widgets={'joining_date':DateWidget(), 'name':forms.TextInput(attrs={'placeholder':'Doctor name'}), 'consultation_fee':forms.NumberInput(attrs={'min':0,'step':'0.01'})}

class AppointmentForm(BootstrapMixin,forms.ModelForm):
    class Meta:
        model=AppointmentRequest
        fields=['doctor','appointment_date','problem']
        widgets={'appointment_date':DateWidget(), 'problem':forms.Textarea(attrs={'rows':3})}
    def __init__(self,*args,patient,**kwargs):
        super().__init__(*args,**kwargs)
        self.patient=patient
        self.fields['doctor'].queryset=Doctor.available.all()
        self.fields['appointment_date'].widget=DateWidget(earliest=timezone.localdate())
    def clean(self):
        d=super().clean()
        day,doctor=d.get('appointment_date'),d.get('doctor')
        if day and day<timezone.localdate(): self.add_error('appointment_date','Choose today or a future date.')
        if day and doctor and AppointmentRequest.objects.filter(patient=self.patient,doctor=doctor,appointment_date=day).exists(): self.add_error('appointment_date','You already requested this doctor on that date.')
        return d
