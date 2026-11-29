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