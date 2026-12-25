from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from .models import Department, Doctor, PatientProfile, AppointmentRequest

User = get_user_model()

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'floor']

class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Doctor
        fields = [
            'id', 'name', 'department', 'department_name',
            'specialization', 'joining_date', 'consultation_fee', 'is_available',
        ]

class PatientRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    phone = serializers.CharField(max_length=16)
    address = serializers.CharField()

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({'confirm_password': "Passwords do not match."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        phone = validated_data.pop('phone')
        address = validated_data.pop('address')

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=password,
        )
        user.is_active = False
        user.save(update_fields=['is_active'])

        PatientProfile.objects.create(user=user, phone=phone, address=address)
        return user

class PatientLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        user = authenticate(
            request=self.context.get('request'),
            username=username,
            password=password,
        )

        if user is None:
            email_user = User.objects.filter(email__iexact=username).first()
            if email_user:
                user = authenticate(
                    request=self.context.get('request'),
                    username=email_user.username,
                    password=password,
                )

        if user is None:
            candidate = User.objects.filter(username=username).first()
            if candidate is None:
                candidate = User.objects.filter(email__iexact=username).first()

            if candidate and candidate.check_password(password) and not candidate.is_active:
                raise serializers.ValidationError("Your account is not activated. Please verify your email.")

            raise serializers.ValidationError("Invalid username/email or password.")

        attrs['user'] = user
        return attrs

class PatientProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = PatientProfile
        fields = ['id', 'username', 'email', 'phone', 'address']
        read_only_fields = ['id', 'username', 'email']

class AppointmentRequestSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.username', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    department_name = serializers.CharField(source='doctor.department.name', read_only=True)

    class Meta:
        model = AppointmentRequest
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'department_name', 'appointment_date', 'problem', 'status',
        ]
        read_only_fields = [
            'id', 'patient', 'patient_name', 'doctor_name', 'department_name', 'status',
        ]

    def validate_appointment_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("Appointment date cannot be in the past.")
        return value

    def validate_doctor(self, value):
        if not value.is_available:
            raise serializers.ValidationError("This doctor is currently unavailable.")
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            doctor = attrs.get('doctor')
            appointment_date = attrs.get('appointment_date')
            if doctor and appointment_date:
                duplicate = AppointmentRequest.objects.filter(
                    patient=request.user,
                    doctor=doctor,
                    appointment_date=appointment_date,
                ).exists()
                if duplicate:
                    raise serializers.ValidationError({
                        'appointment_date': 'You already have an appointment with this doctor on this date.'
                    })
        return attrs


class AppointmentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentRequest
        fields = ['id', 'status']
        read_only_fields = ['id']