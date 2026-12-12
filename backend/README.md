# AQM Backend (Django REST) – VVP Institute of Engineering & Technology, Solapur

REST API for the AQM (Academic Quality Monitoring) Android app.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_data               # loads CSE accounts, subjects, 21 Academic + 10 Personal items
python manage.py runserver 0.0.0.0:8000
```
Local frontend base URL: `http://127.0.0.1:8000/api/` (Android emulator: `http://10.0.2.2:8000/api/`, LAN phone: `http://<PC-LAN-IP>:8000/api/`).
Django admin panel: `/django-admin/`.

## Roles (CSE Department)
`AQM_DEAN`, `PRINCIPAL`, `HOD`, `FACULTY`. Students need no login (direct public PRN-based complaint/query channel).

## Auth
JWT. `POST /api/auth/login/ {username, password}` -> `{access, refresh, user{role,...}}`.
Send `Authorization: Bearer <access>` on all other calls. `POST /api/auth/refresh/ {refresh}`.
`GET /api/auth/me/`, `POST /api/auth/change-password/ {old_password,new_password}`, `POST /api/auth/upload-photo/`.

## Endpoints
| Who | Endpoint | Purpose |
|---|---|---|
| AQM Dean | `POST /api/staff/generate/` {first_name,last_name,role,department,photo} | Generate Login ID + password (shown once) |
| AQM Dean | `/api/staff/`, `POST /api/staff/{id}/suspend/`, `GET /api/staff/credentials-pdf/` | Manage staff, suspend/reactivate, export live Credentials PDF |
| AQM Dean | `/api/login-requests/` (`approve`/`reject`), `/api/name-change-requests/` (`approve`/`reject`) | Review public account & name-change requests |
| Authenticated | `/api/departments/`, `/api/subjects/` | CSE department & subjects |
| Faculty / HOD | `GET /api/checklist-items/?file_type=ACADEMIC|PERSONAL` | AQM index items |
| Faculty / HOD | `GET /api/submissions/my-checklist/?subject=<id>` | Checklist with answers (defaults to 21 Academic items) |
| Faculty / HOD | `POST /api/submissions/` (multipart: item, subject, available, remark, attachment) | File upload & submission (re-post updates) |
| Principal / AQM Dean | `POST /api/submissions/{id}/verify/` {status: VERIFIED/CORRECTION_REQUIRED/REJECTED, remark} | Document verification & remarks |
| HOD | `/api/department-files/` (multipart upload), `GET /api/hod/faculty-status/` | Dept files & faculty verification status |
| Principal / AQM Dean | `POST /api/department-files/{id}/verify/` | Department file verification |
| Principal / AQM Dean | `GET /api/reports/staff-progress/` | Staff compliance & 21-point progress |
| Faculty / HOD / Review | `/api/student-reports/` | Submit & review faculty/HOD Student Grievance reports |
| Student | `POST /api/public/students/complaint/` {prn_number,year,semester,category,subject_title,description} | Direct 14-digit PRN complaint/query (no login) |
| Principal / AQM Dean | `GET/PATCH /api/student-complaints/` | Review & resolve student complaints |
| Public | `POST /api/public/login-requests/`, `POST /api/public/forgot-password/` | Account request & password recovery |

## Production notes
Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`; use PostgreSQL/MySQL and HTTPS
(Android blocks plain HTTP on release builds unless configured); serve `/media/` via nginx.
