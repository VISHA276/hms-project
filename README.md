## Mini Hospital Management System (Backend)

**Stack**: Django, Django REST Framework, PostgreSQL, Google Calendar API, AWS Lambda (Serverless Framework), SMTP email.

### Core Features
- **User roles**: Doctor, Patient (custom `User` model extending `AbstractUser`).
- **Auth**: Session-based signup/login/logout with hashed passwords.
- **Doctor**: Manage own availability slots, view own bookings.
- **Patient**: List doctors, view available slots, book appointments.
- **Booking**: Transactional booking service with race-condition safety.
- **Integrations**:
  - Google Calendar events on confirmed bookings.
  - Serverless email service for signup welcome + booking confirmation.

### Project Structure
- `hms_backend/` – Django project settings & URLs.
- `core/` – Models, serializers, views, services, permissions, integrations.
- `serverless-email/` – AWS Lambda email microservice (Serverless Framework).

### Environment Variables (`.env` in project root)

```env
SECRET_KEY=your-secret-key
DEBUG=1

POSTGRES_DB=hms_db
POSTGRES_USER=hms_user
POSTGRES_PASSWORD=hms_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

EMAIL_LAMBDA_URL=http://localhost:3000/email

# Google Calendar (service account)
GOOGLE_SERVICE_ACCOUNT_FILE=path/to/service-account.json
GOOGLE_DOCTOR_CALENDAR_ID=primary
GOOGLE_PATIENT_CALENDAR_ID=primary
```

For the email Lambda (when deployed), also set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `FROM_EMAIL` in the Lambda environment or `.env` when running `serverless offline`.

### Local Setup
1. **Create and activate venv**
   - `python -m venv venv`
   - Windows PowerShell: `.\venv\Scripts\Activate.ps1`
2. **Install dependencies**
   - `pip install -r requirements.txt`
3. **Database Configuration**
   - **Default**: Uses SQLite (no setup required) - ready to run immediately!
   - **PostgreSQL**: Set `USE_POSTGRESQL=1` in `.env` and configure PostgreSQL connection
4. **Run migrations**
   - `python manage.py makemigrations`
   - `python manage.py migrate`
5. **Run server**
   - `python manage.py runserver`
   - Server will start on http://127.0.0.1:8000

### Serverless Email Service (Local)
1. `cd serverless-email`
2. Install serverless + plugin (globally or in this folder):
   - `npm install` (add `serverless` and `serverless-offline` to `package.json`)
3. Run locally:
   - `serverless offline`
4. Django will call `EMAIL_LAMBDA_URL` (default `http://localhost:3000/email`).

### Key APIs (all `/api/...` use session auth)

- **Signup**: `POST /api/auth/signup/`
  - Body: `{ "username", "name", "email", "role": "doctor"|"patient", "password" }`
- **Login**: `POST /api/auth/login/`
  - Body: `{ "username", "password" }` → sets session cookie.
- **Logout**: `POST /api/auth/logout/`

- **List doctors**: `GET /api/doctors/`
- **Doctor availabilities (doctor only)**:
  - `GET /api/availabilities/`
  - `POST /api/availabilities/` `{ "date", "start_time", "end_time" }`
  - `PATCH/PUT/DELETE /api/availabilities/{id}/`
- **Available slots for a doctor (public)**:
  - `GET /api/availabilities/list_available_for_doctor/?doctor_id={id}`
- **Bookings (session user)**:
  - `GET /api/bookings/` – doctor sees own bookings; patient sees own bookings.
  - `POST /api/bookings/` `{ "availability_slot": <availability_id> }` (patient only).

### Notes
- Passwords are stored using Django's password hashing.
- Booking creation runs inside a DB transaction and locks the slot (`select_for_update`) to avoid double-booking.
- Google Calendar and email calls are best-effort; failures don’t break the core booking transaction in this minimal setup.

