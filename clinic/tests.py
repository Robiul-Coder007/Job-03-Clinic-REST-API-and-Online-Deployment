

from decimal import Decimal
from django.utils import timezone
from rest_framework import status
from datetime import date, timedelta
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from .models import (
    AppointmentRequest, Department, Doctor, PatientProfile,
)

User = get_user_model()

class ClinicAPITestCase(APITestCase):
    def setUp(self):
        self.patient = User.objects.create_user(
            username='patient1',
            email='patient1@example.com',
            password='TestPass123',
        )
        self.patient2 = User.objects.create_user(
            username='patient2',
            email='patient2@example.com',
            password='TestPass123',
        )
        self.admin = User.objects.create_user(
            username='admin1',
            email='admin1@example.com',
            password='AdminPass123',
            is_staff=True,
            is_superuser=True,
        )

        PatientProfile.objects.create(
            user=self.patient,
            phone='01700000001',
            address='Dhaka, Bangladesh',
        )
        PatientProfile.objects.create(
            user=self.patient2,
            phone='01700000002',
            address='Chittagong, Bangladesh',
        )

        self.department = Department.objects.create(name='Medicine Department', floor=2)
        self.child_department = Department.objects.create(name='Child Care Department', floor=3)

        self.doctor = Doctor.objects.create(
            name='Dr. Rafiq Ahmed',
            department=self.department,
            specialization='Medicine',
            joining_date=date(2016, 5, 1),
            consultation_fee=Decimal('800.00'),
            is_available=True,
        )
        self.doctor2 = Doctor.objects.create(
            name='Dr. Tanvir Hasan',
            department=self.child_department,
            specialization='Child',
            joining_date=date(2014, 1, 10),
            consultation_fee=Decimal('900.00'),
            is_available=False,
        )

        self.patient_token = Token.objects.create(user=self.patient)
        self.admin_token = Token.objects.create(user=self.admin)

    def authenticate(self, token):
        self.client.credentials(HTTP_TOKEN=f'Token {token.key}')

    def logout_api_client(self):
        self.client.credentials()

class DepartmentAPITests(ClinicAPITestCase):
    def test_department_list_public_access(self):
        response = self.client.get('/api/departments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)

    def test_department_detail(self):
        response = self.client.get(f'/api/departments/{self.department.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Medicine Department')

class DoctorAPITests(ClinicAPITestCase):
    def test_doctor_list_public_access(self):
        response = self.client.get('/api/doctors/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_doctor_search_by_name(self):
        response = self.client.get('/api/doctors/?search=Rafiq')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_doctor_filter_by_specialization(self):
        response = self.client.get('/api/doctors/?specialization=Medicine')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for doctor in response.data['results']:
            self.assertEqual(doctor['specialization'], 'Medicine')

    def test_doctor_filter_by_availability(self):
        response = self.client.get('/api/doctors/?is_available=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for doctor in response.data['results']:
            self.assertTrue(doctor['is_available'])

    def test_doctor_pagination(self):
        response = self.client.get('/api/doctors/?page=1&page_size=1')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_anonymous_user_cannot_create_doctor(self):
        response = self.client.post(
            '/api/doctors/',
            {
                'name': 'Dr. New Doctor',
                'department': self.department.id,
                'specialization': 'Medicine',
                'joining_date': '2024-01-01',
                'consultation_fee': '700.00',
                'is_available': True,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_create_doctor(self):
        self.authenticate(self.patient_token)
        response = self.client.post(
            '/api/doctors/',
            {
                'name': 'Dr. New Doctor',
                'department': self.department.id,
                'specialization': 'Medicine',
                'joining_date': '2024-01-01',
                'consultation_fee': '700.00',
                'is_available': True,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Doctor.objects.filter(name='Dr. New Doctor').exists())

    def test_non_admin_cannot_delete_doctor(self):
        self.authenticate(self.patient_token)
        response = self.client.delete(f'/api/doctors/{self.doctor.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Doctor.objects.filter(id=self.doctor.id).exists())

    def test_admin_can_delete_doctor(self):
        self.authenticate(self.admin_token)
        response = self.client.delete(f'/api/doctors/{self.doctor.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Doctor.objects.filter(id=self.doctor.id).exists())

class AuthenticationAPITests(ClinicAPITestCase):
    def test_patient_login_with_username(self):
        response = self.client.post(
            '/api/auth/login/',
            {'username': 'patient1', 'password': 'TestPass123'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_patient_login_with_email(self):
        response = self.client.post(
            '/api/auth/login/',
            {'username': 'patient1@example.com', 'password': 'TestPass123'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_with_wrong_password(self):
        response = self.client.post(
            '/api/auth/login/',
            {'username': 'patient1', 'password': 'WrongPassword'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_authentication(self):
        self.authenticate(self.patient_token)
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patient_logout(self):
        self.authenticate(self.patient_token)
        response = self.client.post('/api/auth/logout/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.patient).exists())

class AppointmentAPITests(ClinicAPITestCase):
    def test_patient_can_create_appointment(self):
        self.authenticate(self.patient_token)
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.id,
                'appointment_date': (timezone.localdate() + timedelta(days=5)).isoformat(),
                'problem': 'Fever and headache',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            AppointmentRequest.objects.filter(patient=self.patient, doctor=self.doctor).exists()
        )

    def test_anonymous_user_cannot_create_appointment(self):
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.id,
                'appointment_date': (timezone.localdate() + timedelta(days=5)).isoformat(),
                'problem': 'Fever',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patient_cannot_book_unavailable_doctor(self):
        self.authenticate(self.patient_token)
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor2.id,
                'appointment_date': (timezone.localdate() + timedelta(days=5)).isoformat(),
                'problem': 'General checkup',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patient_cannot_book_duplicate_appointment(self):
        appointment_date = timezone.localdate() + timedelta(days=5)
        AppointmentRequest.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=appointment_date,
            problem='First appointment',
        )
        self.authenticate(self.patient_token)
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.id,
                'appointment_date': appointment_date.isoformat(),
                'problem': 'Duplicate appointment',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patient_can_see_own_appointments(self):
        AppointmentRequest.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=timezone.localdate() + timedelta(days=5),
            problem='Fever',
        )
        self.authenticate(self.patient_token)
        response = self.client.get('/api/appointments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if isinstance(response.data, dict) else response.data
        self.assertEqual(len(results), 1)

    def test_patient_cannot_see_other_patient_appointment(self):
        appointment = AppointmentRequest.objects.create(
            patient=self.patient2,
            doctor=self.doctor,
            appointment_date=timezone.localdate() + timedelta(days=5),
            problem='Headache',
        )
        self.authenticate(self.patient_token)
        response = self.client.get(f'/api/appointments/{appointment.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_can_update_appointment_status(self):
        appointment = AppointmentRequest.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=timezone.localdate() + timedelta(days=5),
            problem='Fever',
        )
        self.authenticate(self.admin_token)
        response = self.client.patch(
            f'/api/appointments/{appointment.id}/status/',
            {'status': 'Approved'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, 'Approved')

    def test_patient_cannot_update_appointment_status(self):
        appointment = AppointmentRequest.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=timezone.localdate() + timedelta(days=5),
            problem='Fever',
        )
        self.authenticate(self.patient_token)
        response = self.client.patch(
            f'/api/appointments/{appointment.id}/status/',
            {'status': 'Approved'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)