from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import Department, Doctor, PatientProfile, AppointmentRequest

User = get_user_model()

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    phone = serializers.CharField(max_length=16, required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)

    def validate_username(self, value):
        field = User._meta.get_field('username')
        try:
            field.run_validators(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('Username already exists.')
        return value

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Email already registered.')
        return value

    def validate(self, data):
        try:
            validate_password(data['password'], User(username=data['username'], email=data['email']))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': exc.messages})
        return data

    def create(self, data):
        phone = data.pop('phone', '')
        address = data.pop('address', '')
        user = User.objects.create_user(**data, is_active=False)
        PatientProfile.objects.create(user=user, phone=phone, address=address)
        return user

class ActiveSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField()

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'floor']

class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    class Meta:
        model = Doctor
        fields = ['id', 'name', 'department', 'department_name', 'specialization', 'joining_date', 'consultation_fee', 'is_available']

class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentRequest
        fields = ['id', 'patient', 'doctor', 'appointment_date', 'problem', 'status']
        read_only_fields = ['patient', 'status']
        validators = []

    def validate(self, data):
        user = self.context['request'].user
        if AppointmentRequest.objects.filter(patient=user, doctor=data['doctor'], appointment_date=data['appointment_date']).exists():
            raise serializers.ValidationError('Appointment already requested for this date.')
        return data

class AppointmentStatusSerializer(serializers.ModelSerializer):
    status = serializers.ChoiceField(choices=['Approved', 'Rejected'])
    class Meta:
        model = AppointmentRequest
        fields = ['status']
