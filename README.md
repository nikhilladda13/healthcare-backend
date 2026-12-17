# Healthcare Backend (Django + DRF + PostgreSQL + JWT)

A REST API where users register and log in with JWT, manage patients and doctors, and assign doctors to patients.

**Full explanation of every concept:** [CONCEPTS.md](CONCEPTS.md)

## Quick start

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # set DJANGO_SECRET_KEY and DB_* values
python manage.py migrate
python manage.py test
python manage.py runserver
```

Needs a PostgreSQL database matching the `DB_*` values in `.env` (see CONCEPTS.md §22).

## Endpoints

| Area | Endpoints |
|---|---|
| Auth | `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/token/refresh/`, `GET /api/auth/me/` |
| Patients | `GET/POST /api/patients/`, `GET/PUT/PATCH/DELETE /api/patients/<id>/` |
| Doctors | `GET/POST /api/doctors/`, `GET/PUT/PATCH/DELETE /api/doctors/<id>/` |
| Mappings | `GET/POST /api/mappings/`, `GET /api/mappings/<patient_id>/`, `DELETE /api/mappings/<id>/` |

Import `postman_collection.json` into Postman to try them. Login stores the token automatically.
