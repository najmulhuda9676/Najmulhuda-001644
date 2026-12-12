from django.shortcuts import render
from django.http import Http404
from django.views.decorators.http import require_http_methods
from django import forms
from .models import Doctor, Department, PatientProfile, AppointmentRequest
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db import IntegrityError
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from .forms import RegistrationForm, ProfileForm, DoctorForm, AppointmentForm
from .dao import AppointmentDAO

class EnquiryForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(max_length=1000, widget=forms.Textarea(attrs={'rows':4}))
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


def home(request):
    return render(request,'clinic/home.html', {'total':Doctor.objects.count()})

def doctor_list(request):
    q=request.GET.get('q','').strip()
    doctors=Doctor.objects.select_related('department').filter(Q(name__icontains=q)|Q(specialization__icontains=q))
    return render(request,'clinic/doctors.html',{'doctors':doctors,'q':q})

def department(request,name):
    dept=get_object_or_404(Department,name__iexact=name)
    return render(request,'clinic/doctors.html',{'doctors':dept.doctors.all(),'department':dept.name})

def doctor_detail(request,pk):
    doctor=get_object_or_404(Doctor,pk=pk)
    return render(request,'clinic/detail.html',{'doctor':doctor})

def about(request):
    return render(request,'clinic/about.html')

@require_http_methods(['GET','POST'])
def enquiry(request):
    form = EnquiryForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        return render(request,'clinic/enquiry_success.html',{'name':form.cleaned_data['name']})
    return render(request,'clinic/form.html',{'form':form,'heading':'Send an enquiry'})



class StaffMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self): return self.request.user.is_staff

class DoctorManageList(StaffMixin,ListView):
    model=Doctor
    template_name='clinic/manage_doctors.html'
    context_object_name='doctors'

class DoctorCreate(StaffMixin,CreateView):
    model=Doctor
    form_class=DoctorForm
    template_name='clinic/form.html'
    success_url=reverse_lazy('clinic:manage_doctors')

class DoctorUpdate(StaffMixin,UpdateView):
    model=Doctor
    form_class=DoctorForm
    template_name='clinic/form.html'
    success_url=reverse_lazy('clinic:manage_doctors')

class DoctorDelete(StaffMixin,DeleteView):
    model=Doctor
    template_name='clinic/delete.html'
    success_url=reverse_lazy('clinic:manage_doctors')

def register(request):
    form=RegistrationForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        try: form.save()
        except IntegrityError: form.add_error('username','Username already exists.')
        else:
            messages.success(request,'Registration complete. Please log in.')
            return redirect('clinic:login')
    return render(request,'clinic/form.html',{'form':form,'heading':'Patient registration'})

@login_required
def profile(request):
    p=get_object_or_404(PatientProfile,user=request.user)
    form=ProfileForm(request.POST if request.method=='POST' else None,instance=p)
    if request.method=='POST' and form.is_valid():
        form.save(); messages.success(request,'Profile updated.'); return redirect('clinic:profile')
    return render(request,'clinic/form.html',{'form':form,'heading':'Update phone and address'})

@login_required
def appointment_create(request):
    if not PatientProfile.objects.filter(user=request.user).exists(): raise PermissionDenied('Patient account required.')
    form=AppointmentForm(request.POST if request.method=='POST' else None,patient=request.user)
    if request.method=='POST' and form.is_valid():
        try: AppointmentDAO.create(request.user,**form.cleaned_data)
        except IntegrityError: form.add_error('appointment_date','Duplicate appointment request.')
        else:
            messages.success(request,'Appointment requested.'); return redirect('clinic:my_appointments')
    return render(request,'clinic/form.html',{'form':form,'heading':'Request appointment'})

@login_required
def my_appointments(request):
    return render(request,'clinic/appointments.html',{'appointments':AppointmentDAO.list_for(request.user)})

@login_required
def manage_appointments(request):
    if not request.user.is_staff: raise PermissionDenied
    return render(request,'clinic/appointments.html',{'appointments':AppointmentRequest.objects.select_related('patient','doctor'),'staff_view':True})

@login_required
@require_POST
def decide_appointment(request,pk):
    if not request.user.is_staff: raise PermissionDenied
    get_object_or_404(AppointmentRequest,pk=pk)
    try: AppointmentDAO.update_status(pk,request.POST.get('status'))
    except ValueError: messages.error(request,'Invalid status.')
    else: messages.success(request,'Appointment status updated.')
    return redirect('clinic:manage_appointments')
