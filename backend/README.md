# AQM Backend (Django REST) – VVP Institute of Engineering & Technology, Solapur

REST API for the AQM (Academic Quality Monitoring) Android app.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_checklist          # loads 21 Academic + 10 Personal file items
python manage.py createsuperuser         # becomes ADMIN automatically
python manage.py runserver 0.0.0.0:8000
```
Android emulator base URL: `http://10.0.2.2:8000/api/` (real phone: `http://<PC-LAN-IP>:8000/api/`).
Django admin panel: `/django-admin/`.

## Roles (from your notes)
ADMIN, PRINCIPAL, AQM_DEAN, AQM_MEMBER, HOD, FACULTY. Students need no login (shared feedback link).

## Auth
JWT. `POST /api/auth/login/ {username, password}` -> `{access, refresh, user{role,...}}`.
Send `Authorization: Bearer <access>` on all other calls. `POST /api/auth/refresh/ {refresh}`.
`GET /api/auth/me/`, `POST /api/auth/change-password/ {old_password,new_password}`.

## Endpoints
| Who | Endpoint | Purpose |
|---|---|---|
| Admin | `POST /api/admin/users/generate/` {first_name,last_name,role,department} | Generate Login ID + password (shown once) |
| Admin | `/api/admin/users/` CRUD, `POST /api/admin/users/{id}/reset-password/` | Manage users |
| Admin/HOD | `/api/departments/`, `/api/subjects/` | Departments, subjects (class + incharge) |
| Faculty | `GET /api/checklist-items/?file_type=ACADEMIC|PERSONAL` | AQM index items |
| Faculty | `GET /api/submissions/my-checklist/?subject=<id>` (omit subject for Personal File) | Checklist with my answers |
| Faculty | `POST /api/submissions/` (multipart: item, subject, available, remark, attachment) | File upload & submission (re-post updates) |
| AQM Dean/Member | `POST /api/submissions/{id}/verify/` {status: VERIFIED/REJECTED, remark} | Staff file verification checkbox |
| HOD | `/api/department-files/` (multipart upload), `GET /api/hod/faculty-status/` | Dept files + faculty verification status |
| AQM | `POST /api/department-files/{id}/verify/` | Department file verification |
| AQM | `GET /api/aqm-reports/template/`, `POST /api/aqm-reports/`, `GET .../{id}/export-csv/` | Academic Quality Monitoring form (A–F, E/G/A/P) |
| Principal/AQM | `GET /api/reports/staff-progress/`, `/api/reports/aqm-summary/` | Individual progress & AQM reports |
| AQM | `POST /api/feedback-sessions/` {title, subject} -> `share_url` | Create student feedback link |
| Principal/AQM | `GET /api/reports/student-feedback/?session=<id>` | Final student feedback report |
| Student | `GET/POST /api/public/feedback/<token>/` {ratings:{q1:4}, comment} | Feedback via link (no login) |
| Student | `POST /api/public/complaints/` {subject, description, department} | Complaint |
| Principal/AQM/HOD | `GET/PATCH /api/complaints/` | Review complaints |

## Production notes
Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`; use PostgreSQL/MySQL and HTTPS
(Android blocks plain HTTP on release builds unless configured); serve `/media/` via nginx.
