from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

class AvailableDoctorManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    floor = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['name']
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'

    def __str__(self):
        return self.name

class Doctor(models.Model):
    SPECIALIZATIONS = [
        ('Medicine', 'Medicine'),
        ('Child', 'Child'),
        ('Skin', 'Skin'),
        ('Eye', 'Eye'),
    ]
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='doctors')
    specialization = models.CharField(max_length=20, choices=SPECIALIZATIONS)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    is_available = models.BooleanField(default=True)

    objects = models.Manager()
    available = AvailableDoctorManager()

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name

class PatientProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient_profile')
    phone = models.CharField(max_length=16)
    address = models.TextField()

    class Meta:
        verbose_name = 'Patient Profile'
        verbose_name_plural = 'Patient Profiles'

    def __str__(self):
        return self.user.username

class AppointmentRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='appointment_requests')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointment_requests')
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)

    class Meta:
        ordering = ['-appointment_date', '-pk']
        constraints = [models.UniqueConstraint(
                fields=['patient', 'doctor', 'appointment_date'],
                name='unique_patient_doctor_date'
            )
        ]

    def __str__(self):
        return f'{self.patient.username} - {self.doctor.name} - {self.appointment_date}'