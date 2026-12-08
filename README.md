# AuraLog – Migraine Attack Logger & Clinical Tracking System

AuraLog is a role-based web application built with Django and Supabase (PostgreSQL) that helps migraine patients log attack episodes, pain severity, symptoms, and triggers, while allowing healthcare providers to review shared clinical logs prior to consultations.

## Core Feature (Project Development 2): Migraine Attack Logger
- **Patient Capabilities:** Full CRUD (Create, Read, Update, Delete) for migraine episodes (`start_time`, `end_time`, `severity_score` 1–10, `symptoms`, `triggers`, `medication_taken`, `notes`, and doctor-sharing toggle).
- **Healthcare Provider (Doctor) Capabilities:** Read-only clinical view of patient migraine episodes marked as shared (`is_shared_with_doctor=True`).
- **Validation & Security:** Enforces authentication, role-based access control (`@role_required`), record ownership (`patient=request.user`), and form validation (preventing future start times or end times earlier than start times).

## Local Setup Instructions
1. Clone the repository:
   ```bash
   git clone [https://github.com/marygracemaquiling/AuraLog-Maquiling-MaryGrace-G2.git](https://github.com/marygracemaquiling/AuraLog-Maquiling-MaryGrace-G2.git)
   cd AuraLog-Maquiling-MaryGrace-G2

## Running Tests
Activate your virtual environment and run the Django test suite:

```bash
venv\Scripts\activate.bat
python manage.py test --keepdb

## Testing Custom Error Pages (404 / 500)

Django renders custom `templates/404.html` and `templates/500.html` pages when `DEBUG` is set to `False` in `.env`:

1. Ensure `ALLOWED_HOSTS` includes `127.0.0.1` and `localhost` (or your host).
2. Set `DEBUG=False` in `.env` and restart the development server.
3. Visit a nonexistent route (such as `/nonexistent-page/`) to verify the custom `404` page.
4. Set `DEBUG=True` back in `.env` if you want Django's debug view during local development.

## Deployment & Live Access

- **Live Deployment URL:** `https://auralog-4c34.onrender.com`
- **GitHub Repository:** `https://github.com/marygracemaquiling/AuraLog-Maquiling-MaryGrace-G2`

### Test Accounts (Test Passwords Only)

| Role | Username / Email | Test Password | Sample Data Included |
| :--- | :--- | :--- | :--- |
| **Patient** | `marygrace@cit.edu` | `hellomarie123..` | Sample migraine attack logs and shared clinical records |
| **Doctor** | `mariegrace@cit.edu` | `hellomary123..` | Access to shared patient migraine records |

### Deployment Steps Followed

1. **Production Dependencies:** Installed `gunicorn` and `whitenoise` in the virtual environment and updated `requirements.txt`.
2. **Production Settings (`auralog_project/settings.py`):**
   - Configured `DEBUG` to read from the `DEBUG` environment variable (set to `False` on Render).
   - Configured `SECRET_KEY` and Supabase PostgreSQL credentials (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`) via environment variables.
   - Configured `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` from environment variables to include the Render HTTPS domain.
   - Added `WhiteNoiseMiddleware` right after `SecurityMiddleware` and configured `STATIC_ROOT` (`staticfiles`) and `CompressedManifestStaticFilesStorage` for static assets.
3. **Render Web Service & Database:**
   - Connected the `main` branch of `AuraLog-Maquiling-MaryGrace-G2` to a Render Web Service backed by Supabase PostgreSQL.
   - Set the build command to `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` and the start command to `gunicorn auralog_project.wsgi:application`.
4. **Post-Deployment Verification:** Verified public HTTPS access, role-based login and migraine logging workflows, sample data visibility, and custom `404` error page rendering on invalid routes.