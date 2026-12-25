from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PatientRegistrationView, ActivateAccountView, PatientLoginView, PatientLogoutView, PatientProfileView, 
    DepartmentListView, DepartmentDetailView, DepartmentCreateView, DoctorViewSet, AppointmentListCreateView, AppointmentDetailView, AppointmentStatusUpdateView
)

router = DefaultRouter()
router.register('doctors', DoctorViewSet, basename='doctor')

urlpatterns = [
    path('auth/register/', PatientRegistrationView.as_view(), name='patient-register'),
    path('auth/activate/', ActivateAccountView.as_view(), name='activate-account'),
    path('auth/login/', PatientLoginView.as_view(), name='patient-login'),
    path('auth/logout/', PatientLogoutView.as_view(), name='patient-logout'),
    path('auth/profile/', PatientProfileView.as_view(), name='patient-profile'),

    path('departments/', DepartmentListView.as_view(), name='department-list'),
    path('departments/create/', DepartmentCreateView.as_view(), name='department-create'),
    path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department-detail'),

    path('appointments/', AppointmentListCreateView.as_view(), name='appointment-list-create'),
    path('appointments/<int:pk>/', AppointmentDetailView.as_view(), name='appointment-detail'),
    path('appointments/<int:pk>/status/', AppointmentStatusUpdateView.as_view(), name='appointment-status-update'),

    path('', include(router.urls)),
]