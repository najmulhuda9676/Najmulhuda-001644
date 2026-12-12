from django.contrib.auth import get_user_model
from django.core import mail
from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from .models import Department, Doctor, AppointmentRequest

User = get_user_model()

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', RETURN_ACTIVATION_TOKEN=True)
class ClinicTests(APITestCase):
    def setUp(self):
        self.department = Department.objects.create(name='Medicine', floor=1)
        self.doctor = Doctor.objects.create(name='Dr. Rafiq', department=self.department,
            specialization='Medicine', joining_date='2020-01-01', consultation_fee=500)
        self.user = User.objects.create_user('patient', 'patient@example.com', 'StrongPass!917')
        self.admin = User.objects.create_user('admin', 'admin@example.com', 'StrongPass!917', is_staff=True)

    def header(self, user):
        return {'HTTP_TOKEN': 'Token ' + Token.objects.get_or_create(user=user)[0].key}

    def test_register_activate_login(self):
        data = {'username':'newuser', 'email':'new@example.com', 'password':'Clinic!Strong927'}
        r = self.client.post('/api/register', data, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(set(r.data), {'email','token'})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('token=', mail.outbox[0].body)
        self.assertEqual(self.client.post('/api/login', {'username':data['username'],'password':data['password']}).status_code,401)
        self.assertEqual(self.client.post('/api/active', {'email':'other@example.com','token':r.data['token']}).status_code,400)
        a = self.client.post('/api/active', r.data, format='json')
        self.assertEqual(a.status_code,200)
        self.assertEqual(set(a.data), {'message'})
        self.assertEqual(self.client.post('/api/active',r.data).status_code,400)
        l = self.client.post('/api/login', {'username':data['username'],'password':data['password']}, format='json')
        self.assertEqual(l.status_code,200)
        self.assertEqual(set(l.data), {'token'})
        self.assertNotEqual(l.data['token'],r.data['token'])

    def test_public_read_search_filter_pagination(self):
        for i in range(6):
            Doctor.objects.create(name=f'Dr. Test {i}', department=self.department, specialization='Medicine',joining_date='2020-01-01',consultation_fee=500)
        r = self.client.get('/api/doctors/?search=Medicine&specialization=Medicine&is_available=true')
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.data['count'],7)
        self.assertEqual(len(r.data['results']),5)
        self.assertEqual(len(self.client.get('/api/doctors/?page=2').data['results']),2)
        self.assertEqual(self.client.get('/api/departments/').status_code,200)

    def test_permissions_and_custom_header(self):
        payload = {'name':'Dr. Exam','department':self.department.pk,'specialization':'Eye','joining_date':'2021-01-01','consultation_fee':'600.00','is_available':True}
        self.assertEqual(self.client.post('/api/doctors/',payload).status_code,401)
        self.assertEqual(self.client.post('/api/doctors/',payload,HTTP_TOKEN='Token invalid').status_code,401)
        r=self.client.post('/api/doctors/',payload,format='json',**self.header(self.user))
        self.assertEqual(r.status_code,201)
        path=f'/api/doctors/{r.data["id"]}/'
        self.assertEqual(self.client.patch(path,{'consultation_fee':'750.00'},**self.header(self.user)).status_code,200)
        self.assertEqual(self.client.delete(path,**self.header(self.user)).status_code,403)
        self.assertEqual(self.client.delete(path,**self.header(self.admin)).status_code,204)

    def test_appointment_status_and_mail(self):
        payload={'doctor':self.doctor.pk,'appointment_date':'2030-01-01','problem':'Checkup'}
        r=self.client.post('/api/appointments/',payload,format='json',**self.header(self.user))
        self.assertEqual(r.status_code,201)
        self.assertEqual(self.client.post('/api/appointments/',payload,format='json',**self.header(self.user)).status_code,400)
        path=f'/api/appointments/{r.data["id"]}/'
        self.assertEqual(self.client.patch(path,{'status':'Approved'},**self.header(self.user)).status_code,403)
        with self.captureOnCommitCallbacks(execute=True):
            r=self.client.patch(path,{'status':'Approved'},**self.header(self.admin))
        self.assertEqual(r.status_code,200)
        self.assertEqual(AppointmentRequest.objects.get().status,'Approved')
        self.assertIn('approved',mail.outbox[-1].body)
