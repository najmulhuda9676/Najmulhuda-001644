import re

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .data import DEPARTMENTS, DOCTORS


def home(request):
    context = {
        'doctors': DOCTORS,
        'available_count': sum(1 for d in DOCTORS if d['available']),
        'departments': DEPARTMENTS,
    }
    return render(request, 'clinic/home.html', context)


def doctor_list(request):
    """List of doctors, searchable by name and specialization (?q=...)."""
    query = request.GET.get('q', '').strip()
    doctors = DOCTORS
    if query:
        q = query.lower()
        doctors = [d for d in DOCTORS
                   if q in d['name'].lower() or q in d['specialization'].lower()]
    return render(request, 'clinic/doctor_list.html',
                  {'doctors': doctors, 'query': query})


def department_doctors(request, slug):
    """Doctors of one department (URL parameter)."""
    name = DEPARTMENTS.get(slug)
    if name is None:
        raise Http404('Department not found')
    doctors = [d for d in DOCTORS if d['department'] == name]
    return render(request, 'clinic/department.html',
                  {'department': name, 'doctors': doctors})


def doctor_detail(request, doctor_id):
    """Details of one doctor; 404 for an unknown doctor."""
    doctor = next((d for d in DOCTORS if d['id'] == doctor_id), None)
    if doctor is None:
        raise Http404('Doctor not found')
    return render(request, 'clinic/doctor_detail.html', {'doctor': doctor})


def about(request):
    return render(request, 'clinic/about.html')


@require_http_methods(['GET', 'POST'])
def enquiry(request):
    """Accepts only GET and POST (other methods get 405)."""
    if request.method == 'GET':
        return render(request, 'clinic/enquiry.html', {'values': {}, 'errors': {}})

    values = {k: request.POST.get(k, '').strip() for k in ('name', 'email', 'message')}
    errors = {}
    if not values['name']:
        errors['name'] = 'Please enter your name.'
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', values['email']):
        errors['email'] = 'Please enter a valid email address.'
    if len(values['message']) < 10:
        errors['message'] = 'Message must be at least 10 characters.'

    if errors:
        messages.error(request, 'Please correct the errors below.')
        return render(request, 'clinic/enquiry.html',
                      {'values': values, 'errors': errors})

    messages.success(request, f"Thank you, {values['name']}! Your enquiry has been received.")
    return redirect('clinic:enquiry')
