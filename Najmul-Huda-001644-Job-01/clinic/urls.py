from django.urls import path

from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.home, name='home'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/<int:doctor_id>/', views.doctor_detail, name='doctor_detail'),
    path('department/<slug:slug>/', views.department_doctors, name='department'),
    path('enquiry/', views.enquiry, name='enquiry'),
    path('about/', views.about, name='about'),
]
