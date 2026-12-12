from django.urls import path
from . import views
app_name = 'clinic'
urlpatterns = [
    path('', views.home, name='home'),
    path('doctors/', views.doctor_list, name='doctors'),
    path('doctors/<int:pk>/', views.doctor_detail, name='doctor_detail'),
    path('department/<str:name>/', views.department, name='department'),
    path('about/', views.about, name='about'),
    path('enquiry/', views.enquiry, name='enquiry'),
]


from django.contrib.auth.views import LoginView, LogoutView
urlpatterns += [
    path('register/', views.register, name='register'),
    path('login/', LoginView.as_view(template_name='clinic/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('appointments/new/', views.appointment_create, name='appointment_create'),
    path('appointments/mine/', views.my_appointments, name='my_appointments'),
    path('staff/doctors/', views.DoctorManageList.as_view(), name='manage_doctors'),
    path('staff/doctors/add/', views.DoctorCreate.as_view(), name='doctor_add'),
    path('staff/doctors/<int:pk>/edit/', views.DoctorUpdate.as_view(), name='doctor_edit'),
    path('staff/doctors/<int:pk>/delete/', views.DoctorDelete.as_view(), name='doctor_delete'),
    path('staff/appointments/', views.manage_appointments, name='manage_appointments'),
    path('staff/appointments/<int:pk>/decide/', views.decide_appointment, name='decide_appointment'),
]
