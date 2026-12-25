# Green Life Clinic — REST API

A Django REST Framework-based Clinic Management API for managing departments, doctors, patient accounts, and appointment requests.

## Project Information

* **Project Name:** Job_3_Robiul_1

* **Django App:** clinic

* **Framework:** Django

* **API Framework:** Django REST Framework

* **Authentication:** Custom Token Authentication

* **Database:** SQLite (development)

## Features

### Department Management

* View all departments.

* View department details.

* Create a new department (Admin only).

### Doctor Management

* View all doctors.

* Search doctors by name or department.

* Filter doctors by specialization.

* Filter doctors by availability.

* Pagination with 5 records per page by default.

* Authenticated users can create and update doctors.

* Only Admin users can delete doctors.

### Patient Management

* Patient registration.

* Email account activation.

* Patient login using username or email.

* Token-based authentication.

* Patient profile viewing and updating.

* Patient logout.

### Appointment Management

* Authenticated patients can request appointments.

* Patients can view their own appointments.

* Duplicate appointment prevention.

* Unavailable doctors cannot be booked.

* Admin can approve or reject appointment requests.

* Email notification when appointment status changes.

### API Testing

* Automated API tests using Django REST Framework APITestCase.

* Department API tests.

* Doctor API tests.

* Authentication API tests.

* Appointment API tests.

## Project Structure

```
Job_3_Robiul_1/
│
├── clinic/
│   ├── fixtures/
│   │   └── sample.json
│   ├── migrations/
│   ├── admin.py
│   ├── authentication.py
│   ├── exceptions.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── Job_3_Robiul_1/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── templates/
│   └── index.html
│
├── manage.py
├── requirements.txt
├── requirements-deploy.txt
├── README.md
└── class_diagram.mmd

```

## Installation

### 1. Clone the repository

```
git clone https://github.com/Robiul-Coder007/Job-03-Clinic-REST-API-and-Online-Deployment.git green-life-clinic-api
cd green-life-clinic-api

```

### 2. Create a virtual environment

Windows:

```
python -m venv env
.\env\Scripts\activate

```

Linux / macOS:

```
python -m venv env
source env/bin/activate

```

### 3. Install dependencies

```
pip install -r requirements.txt

```

### 4. Configure environment variables

Create a `.env` file or configure the variables in your hosting provider.

Example:

```
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

```

Do not upload real secrets or credentials to GitHub.

### 5. Run migrations

```
python manage.py makemigrations
python manage.py migrate

```

### 6. Create a superuser

```
python manage.py createsuperuser

```

### 7. Load Sample Data

To load sample departments and doctors:

```
python manage.py loaddata sample.json

```

### 8. Run the development server

```
python manage.py runserver

```

Open:

* Home / API Tester: `http://127.0.0.1:8000/`

* Admin: `http://127.0.0.1:8000/admin/`

* API: `http://127.0.0.1:8000/api/`

## API Endpoints

| Method | Endpoint | Description | 
| ----- | ----- | ----- | 
| GET | `/api/departments/` | Department list | 
| POST | `/api/departments/` | Create department (Admin only) | 
| GET | `/api/departments/1/` | Department details | 
| GET | `/api/doctors/` | Doctor list | 
| POST | `/api/doctors/` | Create doctor | 
| GET | `/api/doctors/1/` | Doctor details | 
| PUT/PATCH | `/api/doctors/1/` | Update doctor | 
| DELETE | `/api/doctors/1/` | Delete doctor (Admin only) | 
| POST | `/api/auth/register/` | Patient registration | 
| GET | `/api/auth/activate/` | Activate patient account | 
| POST | `/api/auth/login/` | Patient login | 
| POST | `/api/auth/logout/` | Patient logout | 
| GET | `/api/auth/profile/` | View patient profile | 
| PUT/PATCH | `/api/auth/profile/` | Update patient profile | 
| GET | `/api/appointments/` | Appointment list | 
| POST | `/api/appointments/` | Create appointment | 
| GET | `/api/appointments/1/` | Appointment details | 
| PATCH | `/api/appointments/1/status/` | Update appointment status | 

Replace `1` with the actual database ID.

## Search, Filtering and Pagination

Search doctor by name:

```
/api/doctors/?search=Rafiq

```

Search by department:

```
/api/doctors/?search=Medicine

```

Filter by specialization:

```
/api/doctors/?specialization=Medicine

```

Filter available doctors:

```
/api/doctors/?is_available=true

```

Pagination:

```
/api/doctors/?page=1&page_size=5

```

## Authentication

This project uses a custom token authentication header.

Include the following header in protected API requests:

```
token: Token YOUR_TOKEN_KEY

```

Login first to receive a token.

## Automated Testing

Run all clinic tests:

```
python manage.py test clinic

```

Run specific test classes:

```
python manage.py test clinic.tests.DoctorAPITests

```

```
python manage.py test clinic.tests.AuthenticationAPITests

```

```
python manage.py test clinic.tests.AppointmentAPITests

```

## Admin Dashboard

Visit:

```
/admin/

```

Log in using the superuser account to manage departments, doctors, patients, and appointment requests.

## Deployment

Production deployment requires:

* `DEBUG=False`

* A secure environment-based `SECRET_KEY`

* Correct `ALLOWED_HOSTS`

* Production email configuration

* Static file configuration

* A production database where appropriate

* HTTPS

See the hosting provider's deployment instructions and configure the environment variables there.

## Class Diagram

See `class_diagram.mmd` for the database relationship diagram.

## License

This project was developed as an educational Django REST API project.