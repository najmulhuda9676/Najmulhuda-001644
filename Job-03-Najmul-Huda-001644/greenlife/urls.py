from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from rest_framework.routers import SimpleRouter
from clinic import views

router = SimpleRouter()
router.register('departments', views.DepartmentViewSet)
router.register('doctors', views.DoctorViewSet, basename='doctor')
router.register('appointments', views.AppointmentViewSet, basename='appointment')
urlpatterns = [
    path('', TemplateView.as_view(template_name='index.html'), name='tester'),
    path('admin/', admin.site.urls),
    re_path(r'^api/register/?$', views.register, name='register'),
    re_path(r'^api/active/?$', views.active, name='active'),
    re_path(r'^api/login/?$', views.login, name='login'),
    path('api/', include(router.urls)),
]
