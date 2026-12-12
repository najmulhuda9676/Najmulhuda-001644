from django.test import TestCase
from django.urls import reverse
class DirectoryTests(TestCase):
    fixtures=["sample.json"]
    def test_search(self):
        response=self.client.get(reverse('clinic:doctors'),{'q':'skin'})
        self.assertContains(response,'Dr. Salma Begum')
        self.assertNotContains(response,'Dr. Rafiq Ahmed')
    def test_missing_doctor(self):
        self.assertEqual(self.client.get(reverse('clinic:doctor_detail',args=[999])).status_code,404)
    def test_enquiry_methods(self):
        url=reverse('clinic:enquiry')
        self.assertEqual(self.client.put(url).status_code,405)
        self.assertContains(self.client.post(url,{'name':'Test','email':'test@example.com','message':'Hello'}),'Thank you')


from django.contrib.auth.models import User
from django.utils import timezone
from .models import Doctor, PatientProfile, AppointmentRequest
class AppointmentTests(TestCase):
    fixtures=['sample.json']
    def setUp(self):
        self.user=User.objects.create_user('patient',password='Test-pass-834!')
        PatientProfile.objects.create(user=self.user,phone='01712345678',address='Dhaka')
        self.client.force_login(self.user)
    def test_duplicate_request(self):
        data={'doctor':1,'appointment_date':timezone.localdate(),'problem':'Routine visit'}
        url=reverse('clinic:appointment_create')
        self.assertEqual(self.client.post(url,data).status_code,302)
        self.assertEqual(self.client.post(url,data).status_code,200)
        self.assertEqual(AppointmentRequest.objects.count(),1)
    def test_patient_not_staff(self):
        self.assertEqual(self.client.get(reverse('clinic:manage_doctors')).status_code,403)
