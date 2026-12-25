from django.core import signing
from django.urls import reverse
from django.conf import settings
from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework.filters import SearchFilter
from rest_framework.viewsets import ModelViewSet
from rest_framework.authtoken.models import Token
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from .permissions import IsAdminOrReadOnly
from .models import Department, Doctor, PatientProfile, AppointmentRequest
from .serializers import (
    DepartmentSerializer, DoctorSerializer, PatientRegistrationSerializer, PatientLoginSerializer, 
    PatientProfileSerializer, AppointmentRequestSerializer, AppointmentStatusSerializer
)

User = get_user_model()

ACTIVATION_SALT = 'clinic-account-activation'
ACTIVATION_MAX_AGE = 60 * 60 * 24

class PatientRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PatientRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        activation_token = signing.dumps({'user_id': user.pk}, salt=ACTIVATION_SALT)
        activation_path = reverse('activate-account')
        activation_url = request.build_absolute_uri(f'{activation_path}?token={activation_token}')

        email_sent = send_mail(
            subject='Activate Your Green Life Clinic Account',
            message=(
                f'Hello {user.username},\n\n'
                'Thank you for registering at Green Life Clinic.\n'
                'Please activate your account using this link:\n\n'
                f'{activation_url}\n\n'
                'This link will expire after 24 hours.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        response_data = {
            'message': 'Registration successful. Please check your email to activate your account.',
            'email_sent': bool(email_sent),
        }
        if settings.DEBUG and getattr(settings, 'RETURN_ACTIVATION_TOKEN', False):
            response_data['activation_token'] = activation_token

        return Response(response_data, status=status.HTTP_201_CREATED)

class ActivateAccountView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        activation_token = request.query_params.get('token')
        if not activation_token:
            return Response({'error': 'Activation token is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            payload = signing.loads(activation_token, salt=ACTIVATION_SALT, max_age=ACTIVATION_MAX_AGE)
        except signing.SignatureExpired:
            return Response({'error': 'Activation link has expired.'}, status=status.HTTP_400_BAD_REQUEST)
        except signing.BadSignature:
            return Response({'error': 'Invalid activation link.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(pk=payload['user_id'])
        except (User.DoesNotExist, KeyError, TypeError):
            return Response({'error': 'Invalid activation user.'}, status=status.HTTP_400_BAD_REQUEST)

        if user.is_active:
            return Response({'message': 'Your account is already activated.'}, status=status.HTTP_200_OK)

        user.is_active = True
        user.save(update_fields=['is_active'])
        return Response(
            {'message': 'Your account has been activated successfully. You can now log in.'},
            status=status.HTTP_200_OK,
        )

class PatientLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PatientLoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)

        return Response(
            {
                'message': 'Login successful.',
                'token': token.key,
                'user': {'id': user.id, 'username': user.username, 'email': user.email},
            },
            status=status.HTTP_200_OK,
        )

class PatientLogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if isinstance(request.auth, Token):
            request.auth.delete()
        return Response({'message': 'Logout successful.'}, status=status.HTTP_200_OK)

class PatientProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = PatientProfileSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'put', 'patch', 'head', 'options']

    def get_object(self):
        return get_object_or_404(PatientProfile, user=self.request.user)

class DepartmentListView(generics.ListAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [AllowAny]

class DepartmentDetailView(generics.RetrieveAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [AllowAny]

class DepartmentCreateView(generics.CreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminUser]

class DoctorPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 20

class DoctorViewSet(ModelViewSet):
    queryset = Doctor.objects.select_related('department').all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = DoctorPagination
    filter_backends = [SearchFilter]
    search_fields = ['name', 'department__name']

    def get_queryset(self):
        queryset = super().get_queryset()

        specialization = self.request.query_params.get('specialization')
        if specialization:
            queryset = queryset.filter(specialization__iexact=specialization)

        availability = self.request.query_params.get('is_available')
        if availability is not None:
            value = availability.strip().lower()
            if value in ['true', '1', 'yes']:
                queryset = queryset.filter(is_available=True)
            elif value in ['false', '0', 'no']:
                queryset = queryset.filter(is_available=False)

        return queryset

class AppointmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AppointmentRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = AppointmentRequest.objects.select_related('patient', 'doctor', 'doctor__department')
        if user.is_staff:
            return queryset.all()
        return queryset.filter(patient=user)

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

class AppointmentDetailView(generics.RetrieveAPIView):
    serializer_class = AppointmentRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = AppointmentRequest.objects.select_related('patient', 'doctor', 'doctor__department')
        if user.is_staff:
            return queryset.all()
        return queryset.filter(patient=user)

class AppointmentStatusUpdateView(generics.UpdateAPIView):
    queryset = AppointmentRequest.objects.select_related('patient', 'doctor').all()
    serializer_class = AppointmentStatusSerializer
    permission_classes = [IsAdminUser]

    def perform_update(self, serializer):
        appointment = self.get_object()
        old_status = appointment.status

        updated_appointment = serializer.save()
        new_status = updated_appointment.status

        if old_status != new_status and new_status in [
            AppointmentRequest.Status.APPROVED,
            AppointmentRequest.Status.REJECTED,
        ]:
            patient_email = updated_appointment.patient.email
            if patient_email:
                subject = f"Appointment {new_status}"
                message = (
                    f"Dear {updated_appointment.patient.username},\n\n"
                    f"Your appointment status has been updated.\n\n"
                    f"Doctor: {updated_appointment.doctor.name}\n"
                    f"Appointment Date: {updated_appointment.appointment_date}\n"
                    f"Status: {new_status}\n\n"
                    f"Thank you for choosing Green Life Clinic."
                )
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [patient_email], fail_silently=True)