from urllib.parse import urlencode
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction, IntegrityError
from rest_framework import filters, status, viewsets, mixins
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.response import Response
from .models import Department, Doctor, AppointmentRequest
from .serializers import (RegisterSerializer, ActiveSerializer, LoginSerializer,
    DepartmentSerializer, DoctorSerializer, AppointmentSerializer, AppointmentStatusSerializer)

User = get_user_model()
SALT = 'clinic-account-activation'

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        with transaction.atomic():
            user = serializer.save()
            token = signing.dumps({'id': user.pk, 'email': user.email}, salt=SALT)
            link = settings.PUBLIC_BASE_URL + '/?' + urlencode({'email': user.email, 'token': token})
            send_mail('Activate your Green Life Clinic account',
                      f'Open the link and click Activate account (valid for 24 hours):\n{link}',
                      settings.DEFAULT_FROM_EMAIL, [user.email])
    except IntegrityError:
        return Response({'message': 'Account already exists.'}, status=400)
    except (OSError, TimeoutError):
        return Response({'message': 'Email delivery failed. Try again.'}, status=503)
    result = {'email': user.email}
    if settings.RETURN_ACTIVATION_TOKEN:
        result['token'] = token
    return Response(result, status=201)

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def active(request):
    serializer = ActiveSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'message': 'Email and token are required.'}, status=400)
    data = serializer.validated_data
    try:
        payload = signing.loads(data['token'], salt=SALT, max_age=86400)
        user = User.objects.get(pk=payload['id'], email__iexact=data['email'])
        if payload['email'].lower() != user.email.lower():
            raise ValueError('Email mismatch')
    except (signing.BadSignature, User.DoesNotExist, KeyError, ValueError):
        return Response({'message': 'Invalid or expired activation token.'}, status=400)
    if not User.objects.filter(pk=user.pk, is_active=False).update(is_active=True):
        return Response({'message': 'Account already active.'}, status=400)
    return Response({'message': 'Account activated successfully.'})

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(request, **serializer.validated_data)
    if user is None:
        return Response({'message': 'Invalid credentials or inactive account.'}, status=401)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key})

class ReadWriteAdminDelete(BasePermission):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if request.method == 'DELETE':
            return bool(request.user.is_authenticated and request.user.is_staff)
        return bool(request.user.is_authenticated)

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by('id')
    serializer_class = DepartmentSerializer
    permission_classes = [ReadWriteAdminDelete]

    def destroy(self, request, *args, **kwargs):
        from django.db.models.deletion import ProtectedError
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({'message': 'Department has doctors.'}, status=400)

class FivePerPage(PageNumberPagination):
    page_size = 5

class DoctorViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorSerializer
    permission_classes = [ReadWriteAdminDelete]
    pagination_class = FivePerPage
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'department__name']

    def get_queryset(self):
        qs = Doctor.objects.select_related('department').all()
        specialization = self.request.query_params.get('specialization')
        available = self.request.query_params.get('is_available')
        if specialization:
            qs = qs.filter(specialization__iexact=specialization)
        if available is not None:
            if available.lower() in ('true', '1'):
                qs = qs.filter(is_available=True)
            elif available.lower() in ('false', '0'):
                qs = qs.filter(is_available=False)
        return qs

class AppointmentViewSet(mixins.ListModelMixin, mixins.CreateModelMixin,
                         mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        qs = AppointmentRequest.objects.all()
        return qs if self.request.user.is_staff else qs.filter(patient=self.request.user)

    def get_serializer_class(self):
        return AppointmentStatusSerializer if self.action == 'partial_update' else AppointmentSerializer

    def create(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response({'message': 'Duplicate appointment.'}, status=400)

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'message': 'Staff only.'}, status=403)
        return super().partial_update(request, *args, **kwargs)
