# Healthcare Backend: Every Concept Explained

This file explains **what** was built for the Django assignment, **why** it was built that way, and **how** each concept works, step by step. Read it from top to bottom the first time. After that you can use it as a reference.

---

## Table of contents

1. [The big picture](#1-the-big-picture)
2. [Tech stack: what each tool does](#2-tech-stack-what-each-tool-does)
3. [Project structure](#3-project-structure)
4. [How a request flows through Django](#4-how-a-request-flows-through-django)
5. [Concept: Django project vs app](#5-concept-django-project-vs-app)
6. [Concept: settings.py and environment variables](#6-concept-settingspy-and-environment-variables)
7. [Concept: PostgreSQL and the Django ORM](#7-concept-postgresql-and-the-django-orm)
8. [Concept: Models, fields and relationships](#8-concept-models-fields-and-relationships)
9. [Concept: Migrations](#9-concept-migrations)
10. [Concept: Custom User model](#10-concept-custom-user-model)
11. [Concept: Serializers](#11-concept-serializers)
12. [Concept: Validation](#12-concept-validation)
13. [Concept: Views, Generic views and ViewSets](#13-concept-views-generic-views-and-viewsets)
14. [Concept: URLs and Routers](#14-concept-urls-and-routers)
15. [Concept: Authentication with JWT](#15-concept-authentication-with-jwt)
16. [Concept: Permissions and data ownership](#16-concept-permissions-and-data-ownership)
17. [Concept: Error handling](#17-concept-error-handling)
18. [Concept: Pagination](#18-concept-pagination)
19. [Concept: The many-to-many mapping](#19-concept-the-many-to-many-mapping)
20. [Concept: Testing](#20-concept-testing)
21. [Every API with examples](#21-every-api-with-examples)
22. [How to run it](#22-how-to-run-it)
23. [Testing with Postman](#23-testing-with-postman)
24. [Design decisions and interview questions](#24-design-decisions-and-interview-questions)
25. [Glossary](#25-glossary)

---

## 1. The big picture

We are building a **backend**: a server that has no screens. It only receives **HTTP requests** and returns **JSON responses**. A frontend (a React app, a mobile app, Postman) talks to it.

What the system does:

```
 User ──register/login──► gets a JWT token
 User ──(token)──► create / read / update / delete Patients   (only their own)
 User ──(token)──► create / read / update / delete Doctors    (everyone can read)
 User ──(token)──► assign Doctors to their Patients            (mappings)
```

Everything is stored in a **PostgreSQL** database.

---

## 2. Tech stack: what each tool does

| Tool | What it is | Why we need it |
|---|---|---|
| **Python** | Programming language | Django is written in Python |
| **Django** | Web framework | Handles URLs, database (ORM), users, admin panel, security |
| **Django REST Framework (DRF)** | Add-on for Django | Makes it easy to build **JSON APIs**: serializers, API views, permissions |
| **djangorestframework-simplejwt** | Add-on for DRF | Creates and checks **JWT tokens** for login |
| **PostgreSQL** | Relational database | Stores users, patients, doctors and mappings permanently |
| **psycopg2** | Database driver | Lets Python talk to PostgreSQL |
| **python-dotenv** | Small library | Loads secrets from a `.env` file into environment variables |

---

## 3. Project structure

```
healthcare_backend/
├── manage.py              ← command-line tool: runserver, migrate, test...
├── requirements.txt       ← list of Python packages to install
├── .env.example           ← template of the environment variables (safe to commit)
├── .env                   ← real secrets (NEVER commit: listed in .gitignore)
├── .gitignore
│
├── config/                ← the PROJECT (global configuration)
│   ├── settings.py        ← all settings: apps, database, DRF, JWT
│   ├── urls.py            ← root URL table: sends /api/... to each app
│   ├── wsgi.py / asgi.py  ← entry points for production servers
│
├── core/                  ← shared code used by every app
│   ├── models.py          ← TimeStampedModel (created_at / updated_at)
│   ├── permissions.py     ← IsCreatorOrReadOnly
│   ├── exceptions.py      ← custom error handler (uniform error JSON)
│   ├── validators.py      ← phone number validator
│   └── testutils.py       ← helper base class for tests
│
├── accounts/              ← APP: users, register, login
├── patients/              ← APP: patient CRUD
├── doctors/               ← APP: doctor CRUD
└── mappings/              ← APP: patient ↔ doctor assignments
```

Every app has the same files:

| File | Purpose |
|---|---|
| `models.py` | Database tables (Python classes) |
| `serializers.py` | Converts model ↔ JSON and validates input |
| `views.py` | The logic that runs for each request |
| `urls.py` | Which URL goes to which view |
| `admin.py` | Shows the model in the `/admin/` panel |
| `tests.py` | Automated tests |
| `migrations/` | Generated files that create/alter the database tables |

This is a **best practice**: each app has one responsibility (accounts, patients, doctors, mappings). That makes the code easy to find, test and reuse.

---

## 4. How a request flows through Django

Example: `GET /api/patients/5/` with header `Authorization: Bearer <token>`

```
1. Request arrives at Django
2. MIDDLEWARE runs (security headers, sessions, etc.)
3. config/urls.py      "api/patients/" → include("patients.urls")
4. patients/urls.py    router matches "5/" → PatientViewSet.retrieve(pk=5)
5. DRF AUTHENTICATION  JWTAuthentication reads the token → request.user = that user
                       (bad/missing token → 401 Unauthorized)
6. DRF PERMISSIONS     IsAuthenticated? yes → continue (no → 401/403)
7. VIEW                get_queryset() = Patient.objects.filter(created_by=request.user)
                       get_object() finds id=5 inside that queryset (not found → 404)
8. SERIALIZER          converts the Patient object → Python dict → JSON
9. RESPONSE            200 OK  {"id": 5, "name": "...", ...}
```

If anything raises an error in steps 5–8, our **custom exception handler** turns it into a clean JSON error (see section 17).

---

## 5. Concept: Django project vs app

- **Project** (`config/`): the whole website. It has one `settings.py` and one root `urls.py`.
- **App** (`accounts/`, `patients/`…): one feature. A project contains many apps.

Created with:

```bash
django-admin startproject config .     # the "." means "in the current folder"
python manage.py startapp patients
```

An app only "exists" for Django after you add it to `INSTALLED_APPS` in `settings.py`.

---

## 6. Concept: settings.py and environment variables

**Problem:** the database password and the `SECRET_KEY` must never be pushed to GitHub.

**Solution:** keep them in **environment variables**. Locally we put them in a `.env` file:

```env
DJANGO_SECRET_KEY=some-long-random-string
DB_NAME=healthcare_db
DB_PASSWORD=healthcare_pass
```

`settings.py` reads them:

```python
from dotenv import load_dotenv
load_dotenv(BASE_DIR / ".env")          # .env → os.environ

SECRET_KEY = env("DJANGO_SECRET_KEY", required=True)
DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql",
                         "NAME": env("DB_NAME", required=True), ...}}
```

- `.env` is in `.gitignore`, so it is never committed.
- `.env.example` **is** committed. It shows which variables are needed, with fake values.
- `required=True` makes the app **fail at startup** with a clear message if a secret is missing, instead of failing in a confusing way later.
- In production (Render, AWS, Heroku…) you set the same variables in the hosting dashboard, so no `.env` file is needed.

**What is `SECRET_KEY`?** Django uses it to sign things (sessions, password-reset tokens). SimpleJWT also uses it to **sign JWT tokens**. Anyone who knows it can forge login tokens, so it must stay secret.

**`DEBUG`**: `True` shows detailed error pages, which is useful when developing and dangerous in production because it leaks code. Always set it to `False` in production.

---

## 7. Concept: PostgreSQL and the Django ORM

**PostgreSQL** is a relational database: data lives in **tables** with rows and columns, and tables link to each other with **foreign keys**.

**ORM = Object-Relational Mapper.** You write Python and Django writes the SQL for you:

| Python (ORM) | SQL Django generates |
|---|---|
| `Patient.objects.all()` | `SELECT * FROM patients_patient;` |
| `Patient.objects.filter(created_by=user)` | `SELECT * FROM patients_patient WHERE created_by_id = 3;` |
| `Patient.objects.get(pk=5)` | `SELECT ... WHERE id = 5;` (error if 0 or 2+ rows) |
| `patient.save()` | `INSERT ...` or `UPDATE ...` |
| `patient.delete()` | `DELETE FROM ... WHERE id = 5;` |
| `Doctor.objects.filter(specialization__iexact="cardiology")` | `... WHERE UPPER(specialization) = UPPER('cardiology')` |
| `PatientDoctorMapping.objects.filter(patient__created_by=user)` | a `JOIN` across two tables |

Useful ORM ideas used in this project:

- **QuerySet**: a lazy query. Nothing hits the database until you loop over it, count it or serialize it.
- **`__` (double underscore)**: follows relationships (`patient__created_by`) or applies lookups (`email__iexact`).
- **`select_related("doctor")`**: fetches the related doctor in the **same query** using a JOIN. Without it, listing 100 mappings would run 1 + 100 queries (the **N+1 problem**).
- **`.exists()`**: a fast "is there at least one row?" check.

Setting up the database once (in `psql`):

```sql
CREATE USER healthcare_user WITH PASSWORD 'healthcare_pass' CREATEDB;
CREATE DATABASE healthcare_db OWNER healthcare_user;
```

`CREATEDB` is needed because `python manage.py test` creates a temporary test database.

---

## 8. Concept: Models, fields and relationships

A **model** is a Python class. One model is one table, and one attribute is one column.

```python
class Patient(TimeStampedModel):
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name="patients")
    name   = models.CharField(max_length=150)
    age    = models.PositiveIntegerField(validators=[MinValueValidator(0), MaxValueValidator(150)])
    gender = models.CharField(max_length=1, choices=Gender.choices)
    email  = models.EmailField(blank=True)
    phone  = models.CharField(max_length=16, validators=[phone_validator], blank=True)
```

### Field types used

| Field | Stores | Example |
|---|---|---|
| `CharField(max_length=…)` | short text | name |
| `TextField` | long text | medical_history |
| `EmailField` | text that must be a valid email | email |
| `PositiveIntegerField` | whole number ≥ 0 | age |
| `DateTimeField(auto_now_add=True)` | date+time set **once** on create | created_at |
| `DateTimeField(auto_now=True)` | date+time updated on **every save** | updated_at |
| `ForeignKey` | link to another table (many-to-one) | patient.created_by → User |

### Field options

| Option | Meaning |
|---|---|
| `blank=True` | the field may be left empty in forms/serializers (optional) |
| `null=True` | the database column may be NULL (not used for text fields; Django uses `""` instead) |
| `unique=True` | no two rows can have the same value (doctor email, user email) |
| `choices=` | only these values are allowed (`M`, `F`, `O`) |
| `validators=` | extra checks (range, regex) |
| `default=` | value used when none is given |

### `TextChoices`

```python
class Gender(models.TextChoices):
    MALE = "M", "Male"
    FEMALE = "F", "Female"
    OTHER = "O", "Other"
```

The database stores `"M"` and humans see `"Male"`. Any other value is rejected.

### Relationships

| Type | Django field | Example here |
|---|---|---|
| One-to-many | `ForeignKey` | one User **creates many** Patients |
| Many-to-many | a join model with two ForeignKeys | Patients ↔ Doctors via `PatientDoctorMapping` |
| One-to-one | `OneToOneField` | (not used) |

**`on_delete=models.CASCADE`**: if the user is deleted, their patients are deleted too. Other options: `PROTECT` (block the delete) and `SET_NULL` (set the field to empty).

**`related_name="patients"`**: lets you go backwards: `user.patients.all()`.

### Abstract base model (DRY: Don't Repeat Yourself)

```python
class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True    # no table for this class; children inherit the fields
```

`Patient`, `Doctor` and `PatientDoctorMapping` all inherit it, so all of them get timestamps for free.

### `class Meta`

```python
class Meta:
    ordering = ["-created_at"]          # newest first by default ("-" = descending)
    constraints = [models.UniqueConstraint(fields=["patient", "doctor"], name="unique_patient_doctor")]
```

---

## 9. Concept: Migrations

Migrations are **version control for your database schema**.

```bash
python manage.py makemigrations   # compares models.py with the last migration → writes a new migration file
python manage.py migrate          # runs unapplied migration files against PostgreSQL (CREATE TABLE ...)
```

- Each time you change a model, run both commands.
- Migration files (`0001_initial.py`) **are committed** to git so that every developer and the server build the same tables.
- `python manage.py showmigrations` lists which migrations are applied.

---

## 10. Concept: Custom User model

The assignment says: *register with **name, email, and password***. Django's built-in `User` logs in with a **username** and has `first_name`/`last_name`. So we made our own:

```python
class User(AbstractUser):
    username = None                    # remove username
    first_name = None
    last_name = None
    name  = models.CharField(max_length=150)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"           # log in with email
    REQUIRED_FIELDS = ["name"]
    objects = UserManager()            # knows how to create users without a username
```

And in settings: `AUTH_USER_MODEL = "accounts.User"`.

Key points:
- **`AbstractUser`** gives us everything Django's user already has: password hashing, `is_active`, `is_staff`, permissions, `last_login`.
- **`UserManager.create_user()`** calls `user.set_password(password)`. This **hashes** the password (PBKDF2 + salt), so the database never stores the real password.
- ⚠️ **Best practice:** decide on a custom user model **before the first `migrate`**. Changing it later is very painful.
- Elsewhere we never import `User` directly. We use `settings.AUTH_USER_MODEL` (in models) or `get_user_model()` (in code), so the code works with whatever user model is configured.

---

## 11. Concept: Serializers

A **serializer** does three jobs:

1. **Serialize**: Python object → dict → JSON (for responses)
2. **Deserialize**: JSON → validated Python data (for requests)
3. **Validate**: reject bad input with clear error messages

`ModelSerializer` builds the fields automatically from the model:

```python
class PatientSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Patient
        fields = ("id", "name", "age", "gender", ..., "created_by", "created_at")
        read_only_fields = ("id", "created_by", "created_at", "updated_at")
```

How it is used inside a view (DRF does this for you in generic views):

```python
serializer = PatientSerializer(data=request.data)   # incoming JSON
serializer.is_valid(raise_exception=True)           # runs all validation, 400 if bad
serializer.save(created_by=request.user)            # calls create() → INSERT
return Response(serializer.data, status=201)        # outgoing JSON
```

Serializer field tricks used here:

| Code | Effect |
|---|---|
| `read_only_fields` / `ReadOnlyField` | appears in responses, **ignored** in requests (the client can't fake `created_by`) |
| `write_only=True` (password) | accepted in requests, **never** returned in responses |
| `source="created_by.email"` | reads a value from a related object |
| `PrimaryKeyRelatedField(queryset=…)` | accepts an id like `"doctor": 2` and checks that it exists **in that queryset** |
| Nested serializer `doctor = DoctorSerializer()` | returns the full doctor object inside the mapping |

---

## 12. Concept: Validation

Validation happens in **layers**, from cheapest to strongest:

| Layer | Where | Example in this project |
|---|---|---|
| 1. Field type | serializer auto-fields | `age: "abc"` → "A valid integer is required." |
| 2. Model validators | `validators=[…]` on model fields | age 200 → "Ensure this value is less than or equal to 150." |
| 3. Choices | `choices=` | gender "Z" → `"Z" is not a valid choice.` |
| 4. `validate_<field>()` | serializer method for one field | name shorter than 2 chars; email lower-cased and duplicate-checked |
| 5. `validate()` | serializer method for the whole object | password strength; "doctor already assigned to this patient" |
| 6. Database constraints | `unique=True`, `UniqueConstraint` | last line of defence even if code has a bug |

Examples:

```python
def validate_name(self, value):              # one field
    value = value.strip()
    if len(value) < 2:
        raise serializers.ValidationError("Name must be at least 2 characters.")
    return value                               # the returned value is what gets saved

def validate(self, attrs):                     # whole object
    if PatientDoctorMapping.objects.filter(patient=attrs["patient"], doctor=attrs["doctor"]).exists():
        raise serializers.ValidationError({"non_field_errors": ["This doctor is already assigned to this patient."]})
    return attrs
```

**Password validation** uses Django's `AUTH_PASSWORD_VALIDATORS` (minimum 8 characters, not too common, not all numbers, not too similar to the email/name).

**Regex validator** for phones: `^\+?[0-9]{10,15}$` means an optional `+` followed by 10–15 digits.

---

## 13. Concept: Views, Generic views and ViewSets

A **view** receives a request and returns a response. DRF has three levels:

### Level 1: `APIView` (you write everything)

```python
class MappingDetailView(APIView):
    def get(self, request, pk):     ... return Response(...)
    def delete(self, request, pk):  ... return Response(...)
```

We used it for `/api/mappings/<pk>/` because GET and DELETE treat `pk` differently (see section 19).

### Level 2: Generic views (common patterns ready-made)

```python
class RegisterView(generics.CreateAPIView):           # POST only
class MappingListCreateView(generics.ListCreateAPIView):   # GET list + POST
class MeView(generics.RetrieveAPIView):                # GET one object
```

You only set `serializer_class` and `get_queryset()`; DRF writes the GET/POST code.

### Level 3: `ModelViewSet` (full CRUD in a few lines)

```python
class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
```

A `ModelViewSet` gives you these actions:

| Action | HTTP | URL | Status on success |
|---|---|---|---|
| `list` | GET | `/api/patients/` | 200 |
| `create` | POST | `/api/patients/` | 201 Created |
| `retrieve` | GET | `/api/patients/<id>/` | 200 |
| `update` | PUT | `/api/patients/<id>/` | 200 |
| `partial_update` | PATCH | `/api/patients/<id>/` | 200 |
| `destroy` | DELETE | `/api/patients/<id>/` | 204 No Content |

**Hooks** we override:
- `get_queryset()`: which rows this user may see.
- `perform_create()`: add extra data on save (the owner from the token).

**PUT vs PATCH:** PUT replaces the whole object, so you must send **all** required fields. PATCH changes only the fields you send.

---

## 14. Concept: URLs and Routers

Root (`config/urls.py`):

```python
path("api/auth/",     include("accounts.urls")),
path("api/patients/", include("patients.urls")),
path("api/doctors/",  include("doctors.urls")),
path("api/mappings/", include("mappings.urls")),
```

`include()` hands the rest of the URL to the app's own `urls.py`. Each app owns its URLs.

A **Router** writes the URL patterns for a ViewSet automatically:

```python
router = DefaultRouter()
router.register("", PatientViewSet, basename="patient")
urlpatterns = router.urls     # creates "" and "<pk>/" patterns
```

Manual paths are used when there is no ViewSet:

```python
path("<int:pk>/", MappingDetailView.as_view())   # <int:pk> captures a number → passed as pk
```

---

## 15. Concept: Authentication with JWT

### What is a JWT?

**JSON Web Token**: a string with three parts separated by dots:

```
eyJhbGciOiJIUzI1NiJ9 . eyJ1c2VyX2lkIjoxLCJleHAiOjE3...} . 4f9a...signature
      HEADER                     PAYLOAD                     SIGNATURE
```

- **Header**: the algorithm (HS256).
- **Payload**: data such as `user_id`, `exp` (expiry), `token_type`, plus our custom `name` and `email`. ⚠️ It is only **base64-encoded, not encrypted**, so anyone can read it. Never put secrets in it.
- **Signature**: `HMAC(header + payload, SECRET_KEY)`. If anyone changes the payload, the signature no longer matches and the server rejects the token.

### Why JWT (stateless auth)?

The server does **not** store sessions. Each request carries the token, and the server just checks the signature. This scales well and works well for mobile and SPA frontends.

### Access token vs refresh token

| Token | Lifetime (our config) | Used for |
|---|---|---|
| **access** | 60 minutes | sent with every API call: `Authorization: Bearer <access>` |
| **refresh** | 1 day | sent to `/api/auth/token/refresh/` to get a **new access token** without logging in again |

A short access lifetime limits the damage if a token is stolen.

### The flow

```
1. POST /api/auth/register/ {name,email,password}  → user created (+ tokens returned)
2. POST /api/auth/login/    {email,password}       → {access, refresh, user}
3. GET  /api/patients/  with header  Authorization: Bearer <access>
4. (access expired → 401) POST /api/auth/token/refresh/ {refresh} → {access}
```

### The code

settings.py:
```python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework_simplejwt.authentication.JWTAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
}
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(minutes=60), "AUTH_HEADER_TYPES": ("Bearer",), ...}
```

Login view: we extend SimpleJWT's `TokenObtainPairSerializer`:
```python
class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["name"] = user.name        # custom claim
        return token
    def validate(self, attrs):
        data = super().validate(attrs)  # checks email+password, 401 if wrong
        data["user"] = UserSerializer(self.user).data
        return data
```

Because `USERNAME_FIELD = "email"`, SimpleJWT automatically expects `email` + `password`.

Register and login views have:
```python
permission_classes = [AllowAny]     # open to everyone
authentication_classes = []         # don't even look at a token (an expired one would cause a 401)
```

---

## 16. Concept: Permissions and data ownership

**Authentication** asks: *who are you?* (the JWT)
**Authorization / permissions** ask: *what are you allowed to do?*

### Global default: everything is locked

`DEFAULT_PERMISSION_CLASSES = IsAuthenticated` means every endpoint needs a valid token unless it explicitly says `AllowAny`. This is "secure by default": forgetting a permission does not open a hole.

### Patients: private to the creator (row-level filtering)

```python
def get_queryset(self):
    return Patient.objects.filter(created_by=self.request.user)
```

User B asking for User A's patient #5 gets **404 Not Found**, not 403. This is deliberate: it doesn't even reveal that patient #5 exists. This matters for health data.

```python
def perform_create(self, serializer):
    serializer.save(created_by=self.request.user)
```

The owner is taken from the **token**, never from the request body, so nobody can create records "as" another user.

### Doctors: shared directory, but only the creator can edit

The spec says *"GET /api/doctors/ – Retrieve **all** doctors"*. So all users read all doctors. For writes we wrote a custom permission:

```python
class IsCreatorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:   # GET, HEAD, OPTIONS
            return True
        return obj.created_by_id == request.user.id
```

`has_permission()` runs for every request. `has_object_permission()` runs when a single object is fetched (retrieve/update/delete). User B editing User A's doctor gets **403 Forbidden**.

### Mappings: only for your own patients

- POST: the `patient` field's queryset is limited to `Patient.objects.filter(created_by=request.user)`, so another user's patient id gives a validation error.
- GET/DELETE: filtered by `patient__created_by=request.user`.

### HTTP status codes you'll see

| Code | Meaning | When |
|---|---|---|
| 200 OK | success | GET, PUT, mapping DELETE |
| 201 Created | new object made | POST |
| 204 No Content | deleted, empty body | patient/doctor DELETE |
| 400 Bad Request | invalid input | validation errors |
| 401 Unauthorized | not logged in / bad or expired token | missing `Authorization` header |
| 403 Forbidden | logged in but not allowed | editing another user's doctor |
| 404 Not Found | doesn't exist **for you** | other user's patient |
| 405 Method Not Allowed | wrong HTTP verb | e.g. PUT on `/api/mappings/1/` |
| 500 Server Error | bug | logged on the server, hidden from the client |

---

## 17. Concept: Error handling

DRF already catches its own exceptions (`ValidationError`, `NotAuthenticated`, `NotFound`…). By default they have **different shapes**:
`{"detail": "Not found."}` vs `{"email": ["..."]}`. A frontend prefers **one shape**. So we registered a custom handler:

```python
REST_FRAMEWORK = {"EXCEPTION_HANDLER": "core.exceptions.custom_exception_handler"}
```

```python
def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)        # let DRF do its normal work first
    if response is not None:                           # a known API error → reshape it
        response.data = {"success": False, "status_code": ..., "message": ..., "errors": ...}
        return response
    if isinstance(exc, IntegrityError):                # DB constraint → 400, not 500
        return Response({...}, status=400)
    logger.exception(...)                              # unknown bug → log it
    return Response({"success": False, "message": "Internal server error."}, status=500)
```

Every error now looks like this:

```json
{
  "success": false,
  "status_code": 400,
  "message": "Validation failed.",
  "errors": {
    "name":   ["Name must be at least 2 characters."],
    "age":    ["Ensure this value is greater than or equal to 0."],
    "gender": ["\"Q\" is not a valid choice."]
  }
}
```

Two more error-handling tools:
- `serializer.is_valid(raise_exception=True)` raises a `ValidationError`, which becomes a 400.
- `get_object_or_404(Model, ...)` raises `Http404`, which becomes a 404.

---

## 18. Concept: Pagination

```python
"DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
"PAGE_SIZE": 20,
```

List endpoints return 20 items at a time:

```json
{ "count": 57, "next": "http://.../api/patients/?page=2", "previous": null, "results": [ ... ] }
```

Without pagination, a list of 100,000 patients would be sent at once and the server would slow down.

---

## 19. Concept: The many-to-many mapping

One patient can see many doctors, and one doctor can treat many patients. That is a **many-to-many** relationship. In a relational database it needs a third table (a **join table**):

```
patients_patient          mappings_patientdoctormapping          doctors_doctor
┌────┬───────┐           ┌────┬────────────┬───────────┐        ┌────┬───────┐
│ id │ name  │           │ id │ patient_id │ doctor_id │        │ id │ name  │
├────┼───────┤           ├────┼────────────┼───────────┤        ├────┼───────┤
│ 1  │ Ravi  │◄──────────│ 1  │     1      │     1     │───────►│ 1  │ Meera │
│    │       │◄──────────│ 2  │     1      │     2     │───────►│ 2  │ John  │
└────┴───────┘           └────┴────────────┴───────────┘        └────┴───────┘
```

We made the join table an **explicit model** (instead of Django's automatic `ManyToManyField`) because the assignment needs mapping **ids** (`DELETE /api/mappings/<id>/`), and because we store extra data (`assigned_by`, `notes`, `created_at`).

`UniqueConstraint(fields=["patient", "doctor"])` stops the same doctor from being assigned to the same patient twice, at the **database** level. The serializer also checks it first so the user gets a friendly message.

### The tricky URL

The assignment lists:

```
GET    /api/mappings/<patient_id>/   → doctors for a PATIENT
DELETE /api/mappings/<id>/           → delete a MAPPING
```

It is the **same URL pattern**, but the number means different things depending on the HTTP method. A normal ViewSet would treat both as a mapping id. So we wrote one `APIView` with separate `get()` and `delete()` methods, each reading `pk` its own way:

```python
def get(self, request, pk):      # pk = patient id
    patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
    ...
def delete(self, request, pk):   # pk = mapping id
    mapping = get_object_or_404(user_mappings(request.user), pk=pk)
    mapping.delete()
```

(In a real project you'd use clearer URLs like `/api/patients/<id>/doctors/`, but we follow the spec exactly. That makes a good point to mention in an interview.)

---

## 20. Concept: Testing

We have 12 automated tests using DRF's `APITestCase`:

```bash
python manage.py test
```

- Django creates a **temporary test database** (`test_healthcare_db`), runs the tests and deletes it, so your real data is never touched.
- `self.client.post(url, data)` simulates an HTTP request without running a server.
- `self.client.credentials(HTTP_AUTHORIZATION="Bearer ...")` logs the test client in.

What the tests check:
- register, duplicate email, weak password, login, wrong password (401)
- patients: no token → 401, full CRUD, **user B can't see user A's patient**, validation errors
- doctors: shared reading, 403 when another user edits, filter by specialization, duplicate email
- mappings: create, list, doctors-for-patient, delete, duplicates, invalid ids, other users' patients

---

## 21. Every API with examples

Base URL: `http://127.0.0.1:8000`. Every endpoint except register and login needs:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Authentication

| Method | URL | Body | Response |
|---|---|---|---|
| POST | `/api/auth/register/` | `{"name":"Nikhil","email":"demo@example.com","password":"Str0ngPass!9"}` | 201 + user + tokens |
| POST | `/api/auth/login/` | `{"email":"demo@example.com","password":"Str0ngPass!9"}` | 200 `{access, refresh, user}` |
| POST | `/api/auth/token/refresh/` *(extra)* | `{"refresh":"<refresh>"}` | 200 `{access}` |
| GET | `/api/auth/me/` *(extra)* | – | current user |

Register response:
```json
{
  "success": true,
  "message": "User registered successfully.",
  "user": {"id": 1, "name": "Nikhil", "email": "demo@example.com", "date_joined": "..."},
  "tokens": {"refresh": "eyJ...", "access": "eyJ..."}
}
```

### Patients

| Method | URL | Notes |
|---|---|---|
| POST | `/api/patients/` | body: `{"name":"Ravi Kumar","age":42,"gender":"M","phone":"+919876543210","address":"...","medical_history":"..."}` |
| GET | `/api/patients/` | only **your** patients, paginated |
| GET | `/api/patients/<id>/` | 404 if it's not yours |
| PUT | `/api/patients/<id>/` | send all required fields (name, age, gender) |
| PATCH | `/api/patients/<id>/` | send only the fields you want to change |
| DELETE | `/api/patients/<id>/` | 204 |

`gender` must be `M`, `F` or `O`. `age` must be 0–150. `phone` must be 10–15 digits with an optional `+`.

Response:
```json
{"id":1,"name":"Ravi Kumar","age":42,"gender":"M","email":"","phone":"","address":"",
 "medical_history":"","created_by":"demo@example.com","created_at":"...","updated_at":"..."}
```

### Doctors

| Method | URL | Notes |
|---|---|---|
| POST | `/api/doctors/` | body: `{"name":"Meera Shah","specialization":"Cardiology","email":"meera@hosp.com","phone":"9876543210","experience_years":10,"hospital":"City Hospital"}` |
| GET | `/api/doctors/` | **all** doctors; optional `?specialization=cardiology` |
| GET | `/api/doctors/<id>/` | any doctor |
| PUT | `/api/doctors/<id>/` | only the creator (else 403) |
| DELETE | `/api/doctors/<id>/` | only the creator (else 403) |

### Mappings

| Method | URL | Notes |
|---|---|---|
| POST | `/api/mappings/` | body: `{"patient":1,"doctor":1,"notes":"Follow-up in 2 weeks"}` |
| GET | `/api/mappings/` | all mappings of your patients |
| GET | `/api/mappings/<patient_id>/` | all doctors of that patient |
| DELETE | `/api/mappings/<mapping_id>/` | remove that assignment |

`GET /api/mappings/1/` response:
```json
{
  "patient_id": 1,
  "patient_name": "Ravi Kumar",
  "doctor_count": 1,
  "doctors": [
    {"mapping_id": 1,
     "doctor": {"id":1,"name":"Meera Shah","specialization":"Cardiology", "...": "..."},
     "notes": "", "assigned_at": "..."}
  ]
}
```

---

## 22. How to run it

```bash
# 1. Go to the project and create a virtual environment
cd healthcare_backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install packages
pip install -r requirements.txt

# 3. Create the PostgreSQL database (once)
psql -U postgres
#   CREATE USER healthcare_user WITH PASSWORD 'healthcare_pass' CREATEDB;
#   CREATE DATABASE healthcare_db OWNER healthcare_user;
#   \q

# 4. Configure secrets
cp .env.example .env              # then edit .env: set a real DJANGO_SECRET_KEY and the DB values

# 5. Create the tables
python manage.py migrate

# 6. (optional) admin user for http://127.0.0.1:8000/admin/
python manage.py createsuperuser

# 7. Run the tests, then the server
python manage.py test
python manage.py runserver
```

Generate a secret key:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## 23. Testing with Postman

A ready-made collection is included: **`postman_collection.json`** (Postman → Import).

1. Run **Auth → Register**, then **Auth → Login**. The Login request has a small test script that saves the `access` token into a collection variable called `token`.
2. All other requests send `Authorization: Bearer {{token}}` automatically.
3. Create a Patient, then a Doctor, then a Mapping (`{"patient":1,"doctor":1}`).
4. Try the error cases: remove the token (401), send `age: -5` (400), and use a second user to access the first user's patient (404).

Doing it by hand: in each request open **Authorization → Type: Bearer Token** and paste the access token.

---

## 24. Design decisions and interview questions

**Why a custom user model?** The spec wants register and login with email + name. Email as `USERNAME_FIELD` is cleaner than faking a username, and Django recommends starting every project with a custom user.

**Why filter in `get_queryset` instead of checking ownership in each method?** One place covers list, retrieve, update and delete, so it is impossible to forget a case. It also returns 404 instead of 403, which hides whether other users' records exist.

**Why are doctors visible to everyone but patients aren't?** The spec says "retrieve **all** doctors" but "patients **created by the authenticated user**". Doctors act like a shared directory, while patients hold private health data.

**Why an explicit mapping model instead of `ManyToManyField`?** We need mapping ids for DELETE, plus extra columns (notes, assigned_by, timestamps).

**Why are validations in both the serializer and the database?** The serializer gives friendly messages. The database constraint guarantees correctness even if two requests arrive at the same moment (a race condition).

**Why `select_related`?** It avoids the N+1 query problem when listing mappings with patient and doctor names.

**How would you improve this for production?**
- `DEBUG=False`, a proper `ALLOWED_HOSTS`, HTTPS, `gunicorn` as the server
- Token blacklisting on logout (`rest_framework_simplejwt.token_blacklist`)
- Rate limiting on login (DRF throttling)
- API docs with `drf-spectacular` (Swagger UI)
- `django-filter` for richer filtering and search
- CORS headers (`django-cors-headers`) if a browser frontend is on a different domain
- Docker + docker-compose for app + PostgreSQL
- Audit logging for medical record changes

---

## 25. Glossary

| Term | Meaning |
|---|---|
| **API** | a way for programs to talk to each other; here, URLs that return JSON |
| **REST** | a style of API: resources (patients) + HTTP verbs (GET/POST/PUT/DELETE) |
| **CRUD** | Create, Read, Update, Delete |
| **Endpoint** | one URL + method, e.g. `POST /api/patients/` |
| **JSON** | text data format: `{"name": "Ravi", "age": 42}` |
| **ORM** | writing database queries as Python code |
| **Migration** | a file describing a change to the database tables |
| **Serializer** | converts objects ↔ JSON and validates input |
| **ViewSet** | one class providing all CRUD actions |
| **Router** | generates URLs for ViewSets automatically |
| **JWT** | a signed token proving who you are |
| **Bearer token** | the `Authorization: Bearer <token>` header format |
| **Authentication** | proving identity (who are you?) |
| **Authorization / Permission** | what you're allowed to do |
| **Foreign key** | a column pointing to a row in another table |
| **Queryset** | a lazy database query in Django |
| **Environment variable** | configuration stored outside the code (secrets) |
| **Virtual environment (venv)** | an isolated folder of Python packages per project |
| **Hashing** | one-way scrambling of passwords; it can't be reversed |
| **Pagination** | returning results in pages instead of all at once |
| **N+1 problem** | running one query per row instead of one query in total |
