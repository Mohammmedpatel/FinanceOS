"""
Quick API integration tests.
Run with: python tests.py
"""
import os, sys, django, json
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import TestCase, Client
from apps.users.models import User
from apps.records.models import FinancialRecord
from datetime import date

client = Client()
results = []

def log(label, passed, detail=''):
    icon = '✅' if passed else '❌'
    results.append(passed)
    print(f"  {icon} {label}" + (f" → {detail}" if detail else ''))

def post(url, data, token=None):
    headers = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
    return client.post(url, json.dumps(data), content_type='application/json', **headers)

def get(url, token=None, params=''):
    headers = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
    return client.get(f'{url}{params}', **headers)

def patch(url, data, token=None):
    headers = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
    return client.patch(url, json.dumps(data), content_type='application/json', **headers)

def delete(url, token=None):
    headers = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
    return client.delete(url, **headers)

print("\n🧪 Running API Tests...\n")

# === AUTH TESTS ===
print("── Auth ──")
r = post('/api/auth/register/', {'email': 'test@test.com', 'username': 'testuser', 'password': 'TestPass@123', 'password2': 'TestPass@123'})
log("Register new user", r.status_code == 201, f"status={r.status_code}")

r = post('/api/auth/register/', {'email': 'test@test.com', 'username': 'testuser2', 'password': 'TestPass@123', 'password2': 'TestPass@123'})
log("Register duplicate email rejected", r.status_code == 400, f"status={r.status_code}")

r = post('/api/auth/login/', {'email': 'admin@finance.com', 'password': 'Admin@123'})
log("Admin login", r.status_code == 200, f"status={r.status_code}")
admin_token = r.json().get('access', '')

r = post('/api/auth/login/', {'email': 'analyst@finance.com', 'password': 'Analyst@123'})
log("Analyst login", r.status_code == 200)
analyst_token = r.json().get('access', '')

r = post('/api/auth/login/', {'email': 'viewer@finance.com', 'password': 'Viewer@123'})
log("Viewer login", r.status_code == 200)
viewer_token = r.json().get('access', '')

r = post('/api/auth/login/', {'email': 'admin@finance.com', 'password': 'wrongpassword'})
log("Wrong password rejected", r.status_code == 401, f"status={r.status_code}")

# === USER TESTS ===
print("\n── Users ──")
r = get('/api/users/', admin_token)
log("Admin can list users", r.status_code == 200, f"count={r.json().get('count')}")

r = get('/api/users/', analyst_token)
log("Analyst cannot list users (403)", r.status_code == 403)

r = get('/api/users/', viewer_token)
log("Viewer cannot list users (403)", r.status_code == 403)

r = get('/api/users/me/', viewer_token)
log("Viewer can view own profile", r.status_code == 200, f"role={r.json().get('role')}")

# === RECORDS TESTS ===
print("\n── Records ──")
r = post('/api/records/', {'amount': 5000, 'type': 'income', 'category': 'Salary', 'date': '2025-01-15'}, admin_token)
log("Admin can create record", r.status_code == 201)
record_id = r.json().get('id')

r = post('/api/records/', {'amount': 5000, 'type': 'income', 'category': 'Salary', 'date': '2025-01-15'}, analyst_token)
log("Analyst cannot create record (403)", r.status_code == 403)

r = post('/api/records/', {'amount': 5000, 'type': 'income', 'category': 'Salary', 'date': '2025-01-15'}, viewer_token)
log("Viewer cannot create record (403)", r.status_code == 403)

r = get('/api/records/', analyst_token)
log("Analyst can list records", r.status_code == 200, f"count={r.json().get('count')}")

r = get('/api/records/', viewer_token)
log("Viewer cannot list records (403)", r.status_code == 403)

r = get('/api/records/', analyst_token, f'?type=income')
log("Filter by type=income", r.status_code == 200)

r = get('/api/records/', analyst_token, f'?category=salary')
log("Filter by category (case-insensitive)", r.status_code == 200)

r = get('/api/records/', analyst_token, f'?date_from=2025-01-01&date_to=2025-12-31')
log("Filter by date range", r.status_code == 200)

r = post('/api/records/', {'amount': -100, 'type': 'income', 'category': 'Test', 'date': '2025-01-15'}, admin_token)
log("Negative amount rejected", r.status_code == 400)

r = post('/api/records/', {'amount': 100, 'type': 'invalid', 'category': 'Test', 'date': '2025-01-15'}, admin_token)
log("Invalid type rejected", r.status_code == 400)

r = patch(f'/api/records/{record_id}/', {'amount': 9999, 'category': 'Updated'}, admin_token)
log("Admin can update record", r.status_code == 200)

r = delete(f'/api/records/{record_id}/', admin_token)
log("Admin can soft-delete record", r.status_code == 200)

r = get(f'/api/records/{record_id}/', analyst_token)
log("Deleted record not visible (404)", r.status_code == 404)

# === DASHBOARD TESTS ===
print("\n── Dashboard ──")
r = get('/api/dashboard/summary/', analyst_token)
log("Analyst can view summary", r.status_code == 200, f"net={r.json().get('net_balance')}")

r = get('/api/dashboard/summary/', viewer_token)
log("Viewer cannot view summary (403)", r.status_code == 403)

r = get('/api/dashboard/by-category/', analyst_token)
log("Category breakdown accessible", r.status_code == 200)

r = get('/api/dashboard/trends/monthly/', analyst_token)
log("Monthly trends accessible", r.status_code == 200)

r = get('/api/dashboard/trends/weekly/', analyst_token)
log("Weekly trends accessible", r.status_code == 200)

r = get('/api/dashboard/recent/', analyst_token, '?limit=5')
log("Recent activity (limit=5)", r.status_code == 200, f"count={len(r.json().get('results', []))}")

# === UNAUTHENTICATED ===
print("\n── Unauthenticated ──")
r = get('/api/records/')
log("No token → 401 on records", r.status_code == 401)

r = get('/api/dashboard/summary/')
log("No token → 401 on dashboard", r.status_code == 401)

# === SUMMARY ===
passed = sum(results)
total = len(results)
print(f"\n{'='*40}")
print(f"  Results: {passed}/{total} tests passed")
print(f"{'='*40}\n")
sys.exit(0 if passed == total else 1)
