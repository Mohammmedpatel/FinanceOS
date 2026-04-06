"""
Seed script - creates sample users and financial records for testing.
Run with: python seed.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from datetime import date, timedelta
import random
from apps.users.models import User
from apps.records.models import FinancialRecord

print("🌱 Seeding database...")

# --- Create Users ---
users_data = [
    {'email': 'admin@finance.com',   'username': 'admin',   'role': 'admin',   'password': 'Admin@123'},
    {'email': 'analyst@finance.com', 'username': 'analyst', 'role': 'analyst', 'password': 'Analyst@123'},
    {'email': 'viewer@finance.com',  'username': 'viewer',  'role': 'viewer',  'password': 'Viewer@123'},
]

created_users = []
for u in users_data:
    user, created = User.objects.get_or_create(email=u['email'], defaults={
        'username': u['username'],
        'role': u['role'],
    })
    if created:
        user.set_password(u['password'])
        user.save()
        print(f"  ✅ Created user: {u['email']} (role: {u['role']})")
    else:
        print(f"  ⚠️  User already exists: {u['email']}")
    created_users.append(user)

admin_user = User.objects.get(email='admin@finance.com')

# --- Create Financial Records ---
categories_income = ['Salary', 'Freelance', 'Investment', 'Bonus', 'Rental']
categories_expense = ['Food', 'Transport', 'Utilities', 'Entertainment', 'Healthcare', 'Shopping']

records_data = []

# Generate 6 months of records
for days_ago in range(180, 0, -5):
    record_date = date.today() - timedelta(days=days_ago)

    # Income record
    records_data.append(FinancialRecord(
        amount=round(random.uniform(5000, 50000), 2),
        type='income',
        category=random.choice(categories_income),
        date=record_date,
        notes=f'Income entry for {record_date}',
        created_by=admin_user,
    ))

    # Expense record
    records_data.append(FinancialRecord(
        amount=round(random.uniform(500, 15000), 2),
        type='expense',
        category=random.choice(categories_expense),
        date=record_date,
        notes=f'Expense entry for {record_date}',
        created_by=admin_user,
    ))

FinancialRecord.all_objects.bulk_create(records_data)
print(f"  ✅ Created {len(records_data)} financial records")

print("\n✅ Seeding complete!")
print("\n📋 Test credentials:")
print("   Admin   -> admin@finance.com   / Admin@123")
print("   Analyst -> analyst@finance.com / Analyst@123")
print("   Viewer  -> viewer@finance.com  / Viewer@123")
print("\n🚀 Run server: python manage.py runserver")
