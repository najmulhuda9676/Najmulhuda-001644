# Green Life Clinic – Job 03 only

Web Application Development with Python, Level 4 | Practical examination

A standalone Django REST Framework application with SQLite, a single HTML/CSS/JS tester, and the four models from Annexure A. No Job 01/02, frontend framework, django-filter or JWT required. Rename the folder to `Job_3_Name_ID` using your own candidate name and ID.

## 1. Run (Windows Command Prompt)

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata sample
python manage.py createsuperuser
python manage.py check
python manage.py test
python manage.py runserver
```

Use Python 3.10+ (3.12 or 3.13 recommended). On Linux/macOS use `python3 -m venv .venv` and `source .venv/bin/activate`. Open http://127.0.0.1:8000/ for the API tester, /admin/ for Django Admin. Registration emails print in the runserver terminal by default. Use the example doctors; floor numbers 1 and 2 are assumed. Do not rerun loaddata over edited sample records.

## 2. Authentication (exact exam contract)

All requests use Content-Type: application/json. The three auth routes support with or without a trailing slash. Other routes use a trailing slash.

POST /api/register
```json
{"username":"patient1","email":"patient1@example.com","password":"Clinic!Strong927"}
```
Optional phone and address. Response 201:
```json
{"email":"patient1@example.com","token":"<activation token>"}
```
User is created inactive, password hashed, patient profile saved. A signed activation link is sent by email. Token expires after 24 hours. The token returned here is NOT the authentication token. In the HTML tester email/token are auto-filled into the activation form. The email link opens the same form prefilled; click Activate account to submit.

POST /api/active
```json
{"email":"patient1@example.com","token":"<activation token>"}
```
Response 200 (only a message):
```json
{"message":"Account activated successfully."}
```
Invalid, expired, mismatched or reused activation tokens return 400 with a message. Login before activation returns 401.

POST /api/login
```json
{"username":"patient1","password":"Clinic!Strong927"}
```
Response 200:
```json
{"token":"<DRF authentication key>"}
```
Use the real login token, not a made-up example, as a custom header on protected routes:
```
token: Token <DRF authentication key>
Content-Type: application/json
```
`CustomTokenAuthentication` reads `HTTP_TOKEN` and delegates to DRF for database lookup and active-user verification. It does not use the standard Authorization header. Tokens remain valid until removed (or user deactivated); revoke via Django admin's Tokens section.

**Security note:** returning an activation token in the registration response permits bypassing actual email ownership verification. This is intentional for the local exam. For a real public deployment set RETURN_ACTIVATION_TOKEN=0 and use the email link only (default when DEBUG=0). Never expose activation or login tokens in public screenshots. Use HTTPS. Do not use this small exam demo for real patient data without additional security/privacy review, rate limits and operational safeguards.

## 3. REST API and expected results

| Method & route | Expected result | Permission |
|---|---|---|
| GET /api/departments/ | 200, list | Anyone |
| GET /api/doctors/ | 200, paginated results | Anyone |
| GET /api/doctors/1/ | 200 | Anyone |
| POST /api/doctors/ | 201 | Active token user |
| PATCH or PUT /api/doctors/ID/ | 200 | Active token user |
| DELETE /api/doctors/ID/ | 204 | Staff/admin token |
| GET /api/appointments/ | 200 | Own records; staff see all |
| POST /api/appointments/ | 201 | Active token user |
| PATCH /api/appointments/ID/ | 200 | Staff only |

Department CRUD uses the same permissions as doctors. Departments with doctors cannot be deleted. Doctor deletion cascades to related appointment requests; only delete disposable exam records.

Create doctor request:
```json
{"name":"Dr. Exam Test","department":1,"specialization":"Medicine","joining_date":"2024-01-01","consultation_fee":"500.00","is_available":true}
```
Search: `/api/doctors/?search=Rafiq` or `?search=Medicine` (name or department). Filter: `?specialization=Medicine&is_available=true`. Page: `?page=1`. Pagination is five results per page; sample only has four doctors, so create two disposable doctors to show page 2. Update using PATCH with `{"consultation_fee":"650.00"}`. Use the created ID, not a fixed ID. Delete with staff token. No token gives 401 on writes; invalid token gives 401; normal-user delete gives 403. Unknown ID gives 404; invalid data gives 400.

Appointment request: POST /api/appointments/ with `{"doctor":1,"appointment_date":"2030-01-01","problem":"General checkup"}`. Patient is taken from token, status defaults to Pending. Duplicate patient/doctor/date rejected. Staff PATCH /api/appointments/ID/ with `{"status":"Approved"}` or `{"status":"Rejected"}`. Model save sends an email after the transaction commits when status changes (including Admin edits). Console email in local demo. Delivery failures are logged, not retried automatically.

## 4. Code map and exam answers

- `clinic/models.py`: Department, Doctor, PatientProfile, AppointmentRequest; foreign keys and OneToOneField; unique appointment constraint.
- `clinic/serializers.py`: validate JSON; model serializers turn ORM data into JSON; registration serializer hashes password through create_user.
- `clinic/authentication.py`: custom header parser, built on DRF TokenAuthentication.
- `clinic/views.py`: auth functions, viewsets, permissions, search, filter, pagination.
- `greenlife/urls.py`: auth paths and router-generated CRUD routes.
- `templates/index.html`: standalone HTML/CSS/JS UI, fetch API requests, token header, JSON/status display. No CDN.
- `clinic/tests.py`: four automated test methods cover activation/login, filtering/pagination, permissions and appointment notifications.
- `class_diagram.pdf` and `.mmd`: original four clinic models plus Django User; DRF's built-in Token model is an additional auth model with a one-to-one User relationship (not shown in original clinic diagram).

## 5. GitHub and online deployment

Commit major stages during the exam, for example:
```
git init
git add .
git commit -m "Build clinic REST API and authentication"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```
For subsequent changes use `git add .`, `git commit -m "Add tests and deployment config"`, `git push`. Create your own repository before pushing. Do not commit .venv, db.sqlite3, .env, passwords or tokens.

Use a Python web host supporting Gunicorn and persistent storage. Build: `sh build.sh`. Start: `gunicorn greenlife.wsgi:application`. Set environment variables in the host dashboard:
```
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=<long random secret>
DJANGO_ALLOWED_HOSTS=<your-hostname>
PUBLIC_BASE_URL=https://<your-hostname>
SQLITE_PATH=/persistent/path/db.sqlite3
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=<smtp host>
EMAIL_PORT=587
EMAIL_HOST_USER=<smtp username>
EMAIL_HOST_PASSWORD=<smtp password>
EMAIL_USE_TLS=1
DEFAULT_FROM_EMAIL=<verified sender email>
RETURN_ACTIVATION_TOKEN=0
```
Set TRUST_PROXY_HTTPS=1 only if your trusted hosting proxy strips untrusted forwarded headers and sets X-Forwarded-Proto correctly. Ensure the persistent directory exists and is writable. Run migrate, loaddata sample once and createsuperuser on the host shell after attaching storage. Verify the homepage, public API and actual SMTP delivery. For exact exam registration response online, RETURN_ACTIVATION_TOKEN=1 may be used only on a temporary exam instance; disable it afterward. SQLite is selected for simplicity; a public production system should use a suitable managed database and production security controls.

## 6. Final submission checklist

- Wear required PPE and follow workplace safety instructions.
- Demonstrate register → activate → login → custom token request.
- Demonstrate public read, token create/update and staff-only delete.
- Demonstrate search/filter/pagination and appointment email.
- Run `python manage.py test` and record actual results.
- Submit project ZIP without virtual environment, class diagram, GitHub URL and live URL. Actual repository and hosting require your accounts; not created here.
- Shut down and clean workplace as instructed.

Verification: source code was syntax-checked; Django runtime tests require local dependency installation. No real hosting or SMTP delivery was performed in the authoring environment.
