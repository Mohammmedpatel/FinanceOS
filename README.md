# FinanceOS — Finance Dashboard Backend

A full-stack finance dashboard built with **Django + Django REST Framework**, featuring role-based access control, financial record management, and analytics — all served from a single Django server.

---

## Tech Stack

| Layer        | Technology                          |
|-------------|--------------------------------------|
| Backend     | Django 5.2 + Django REST Framework   |
| Auth        | JWT (djangorestframework-simplejwt)  |
| Database    | SQLite                               |
| Filtering   | django-filter                        |
| Frontend    | HTML + CSS + Vanilla JS (served by Django) |

---

## Project Structure

```
finance_backend/
├── config/                  # Django project config
│   ├── settings.py          # All settings
│   ├── urls.py              # Root URL routing (frontend + API)
│   └── views.py             # Serves frontend HTML pages
├── apps/
│   ├── users/               # Auth, user model, role management
│   │   ├── models.py        # Custom User with roles
│   │   ├── permissions.py   # IsAdmin, IsAnalystOrAbove, IsActiveUser
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── records/             # Financial records CRUD
│   │   ├── models.py        # FinancialRecord with soft delete
│   │   ├── filters.py       # Date, amount, category filters
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   └── dashboard/           # Analytics & summary APIs
│       ├── views.py
│       └── urls.py
├── templates/
│   └── index.html           # Single page frontend (served by Django)
├── seed.py                  # Creates sample users + records
├── tests.py                 # 31 integration tests
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Role Permissions

| Feature                  | Viewer | Analyst | Admin |
|--------------------------|--------|---------|-------|
| View Dashboard           | ✅     | ✅      | ✅    |
| View Records             | ❌     | ✅      | ✅    |
| Create / Edit / Delete   | ❌     | ❌      | ✅    |
| View Users               | ❌     | ❌      | ✅    |
| Change User Role/Status  | ❌     | ❌      | ✅    |

---

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/finance-dashboard-backend.git
cd finance-dashboard-backend
```

### 2. Create and activate virtual environment
```bash
# Create
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` file
Create a file named `.env` in the root folder and paste:
```
SECRET_KEY=django-insecure-finance-dashboard-secret-key-123
DEBUG=True
ALLOWED_HOSTS=*
```

### 5. Run migrations
```bash
python manage.py migrate
```

### 6. Seed sample data
```bash
python seed.py
```
This creates 3 users and 72 sample financial records.

### 7. Start the server
```bash
python manage.py runserver
```

### 8. Open in browser
```
http://127.0.0.1:8000
```

---

## Test Credentials

| Role    | Email                   | Password     |
|---------|-------------------------|--------------|
| Admin   | admin@finance.com       | Admin@123    |
| Analyst | analyst@finance.com     | Analyst@123  |
| Viewer  | viewer@finance.com      | Viewer@123   |

---

## URL Routes

| URL                        | Description              |
|---------------------------|--------------------------|
| `/`                       | Redirects to dashboard   |
| `/login/`                 | Login page               |
| `/dashboard/`             | Dashboard page           |
| `/records/`               | Records page             |
| `/users/`                 | Users page (Admin only)  |
| `/admin/`                 | Django admin panel       |
| `/api/auth/login/`        | API login → JWT token    |
| `/api/auth/register/`     | API register             |
| `/api/records/`           | Records API              |
| `/api/dashboard/summary/` | Summary analytics API    |

---

## API Reference

### Auth
| Method | Endpoint              | Access | Description         |
|--------|-----------------------|--------|---------------------|
| POST   | `/api/auth/register/` | Public | Register new user   |
| POST   | `/api/auth/login/`    | Public | Login → JWT tokens  |
| POST   | `/api/auth/refresh/`  | Public | Refresh token       |

### Records
| Method | Endpoint              | Access          | Description       |
|--------|-----------------------|-----------------|-------------------|
| GET    | `/api/records/`       | Analyst, Admin  | List with filters |
| POST   | `/api/records/`       | Admin           | Create record     |
| PATCH  | `/api/records/<id>/`  | Admin           | Update record     |
| DELETE | `/api/records/<id>/`  | Admin           | Soft delete       |

### Dashboard
| Method | Endpoint                        | Access         | Description         |
|--------|---------------------------------|----------------|---------------------|
| GET    | `/api/dashboard/summary/`       | Analyst, Admin | Income/expense/net  |
| GET    | `/api/dashboard/by-category/`   | Analyst, Admin | Category breakdown  |
| GET    | `/api/dashboard/trends/monthly/`| Analyst, Admin | Monthly trends      |
| GET    | `/api/dashboard/recent/`        | Analyst, Admin | Recent activity     |

### Filter Records
```
GET /api/records/?type=expense&category=food&date_from=2025-01-01&date_to=2025-12-31
```

---

## Run Tests
```bash
python tests.py
```
31 integration tests covering auth, role enforcement, CRUD, filters, soft delete, and dashboard.

---

## Assumptions & Design Decisions

1. **Email as login** — more realistic than username for a finance system
2. **Soft deletes** — records are flagged with `deleted_at` instead of permanently removed
3. **SQLite** — zero setup for local development, easily swappable to PostgreSQL
4. **Single server** — frontend is served as a Django template, no separate frontend server needed
5. **Viewer role** — can only see the dashboard summary, cannot access records or user management
