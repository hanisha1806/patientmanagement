# Patient Appointment & Prescription System 

A reference implementation for:
- Custom User model with roles (Admin, Doctor, Patient) + separate `DoctorProfile`, `PatientProfile`
- JWT auth (login, refresh, logout)
- Role-based permissions
- Doctor availability + conflict-free appointment booking
- Prescription after completed appointment (with medicines nested)
- Throttling (rate limiting)
- Email notifications via Celery task (appointment confirmation)
- OpenAPI/Swagger (drf-spectacular)
- Postman collection
- Sample `.env` and dummy data

## Stack
- Python 3.11+
- Django 5.x
- Django REST Framework
- djangorestframework-simplejwt (with token blacklist)
- Celery + Redis (broker)
- drf-spectacular for OpenAPI docs

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# copy and adjust env
cp .env.example .env

# run Redis (example with Docker)
docker run -d -p 6379:6379 --name redis redis:7-alpine

# migrate & create superuser
python manage.py migrate
python manage.py createsuperuser

# load dummy data (creates 1 doctor, 1 patient, sample availability)
python manage.py loaddata dummy_data.json

# run celery worker (separate terminal)
celery -A medicare worker -l info

# run server
python manage.py runserver
```

Open:
- Swagger UI: http://127.0.0.1:8000/api/schema/swagger/
- ReDoc:      http://127.0.0.1:8000/api/schema/redoc/

## Auth endpoints
- `POST /api/auth/login/` — obtain access & refresh
- `POST /api/auth/refresh/` — refresh access
- `POST /api/auth/logout/` — blacklist refresh token

## App endpoints
- `POST /api/appointments/` — **Patient** books an appointment (fields: `doctor`, `scheduled_time` ISO, optional `duration_minutes`)
- `GET /api/appointments/my/` — view **your** appointments
- `POST /api/prescriptions/` — **Doctor** creates prescription for a **completed** appointment
- `GET /api/prescriptions/my/` — **Patient** views their prescriptions
- `CRUD /api/availability/` — **Doctor** manages availability windows (date, start_time, end_time, slot_duration)

Throttling scopes (adjust in `settings.py`):
- `auth`: 10/minute
- `appointments`: 20/minute
- `prescriptions`: 20/minute
- `availability`: 30/minute

### Notes
- Emails use Django console backend by default (printed to terminal). Configure SMTP in `.env` and Celery will send actual emails.
- Logout uses SimpleJWT Blacklist — ensure `SIMPLE_JWT["BLACKLIST_AFTER_ROTATION"]=True` and `rest_framework_simplejwt.token_blacklist` is in `INSTALLED_APPS`.

