import os
import django
import uuid

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

from django.contrib.auth import get_user_model
from tenants.models import UniversityTenant

User = get_user_model()

def seed_admins():
    tenant = UniversityTenant.objects.get(id=1)
    
    admins = [
        {"username": "letitia", "name": "Dr. S. Letitia", "role": User.ROLE_DEPT_HEAD, "gender": "female", "dept": "administrative"},
        {"username": "jagadeeswari", "name": "Dr. N. Jagadeeswari", "role": User.ROLE_OFFICER, "gender": "female", "dept": "academic"},
        {"username": "saraswathi", "name": "Dr. K. Saraswathi", "role": User.ROLE_OFFICER, "gender": "female", "dept": "academic"},
        {"username": "jothi", "name": "Prof. B. Jothi", "role": User.ROLE_OFFICER, "gender": "female", "dept": "academic"},
        {"username": "thirugnana", "name": "Dr. N. Thirugnanasambandan", "role": User.ROLE_OFFICER, "gender": "male", "dept": "academic"},
        {"username": "vijayanand", "name": "Dr. S. P. Vijayanand", "role": User.ROLE_OFFICER, "gender": "male", "dept": "examination"},
        {"username": "narayanan", "name": "Dr. K. Narayanan", "role": User.ROLE_OFFICER, "gender": "male", "dept": "examination"},
        {"username": "thirunavuk", "name": "Mr. K. Thirunavukkarasu", "role": User.ROLE_OFFICER, "gender": "male", "dept": "hostel"},
        {"username": "naveena", "name": "Mrs. N. Naveena Begum", "role": User.ROLE_OFFICER, "gender": "female", "dept": "harassment"},
        {"username": "vanathi", "name": "Mrs. S. Vanathi", "role": User.ROLE_OFFICER, "gender": "female", "dept": "harassment"},
        {"username": "priyangaa", "name": "Mrs. A. Priyangaa", "role": User.ROLE_OFFICER, "gender": "female", "dept": "infrastructure"},
        {"username": "vijaya", "name": "Mrs. P. Vijayalakshmi", "role": User.ROLE_OFFICER, "gender": "female", "dept": "infrastructure"},
        {"username": "govindaraj", "name": "Mr. C. Govindaraj", "role": User.ROLE_OFFICER, "gender": "male", "dept": "others"},
        {"username": "megala", "name": "Ms. S. Megala", "role": User.ROLE_OFFICER, "gender": "female", "dept": "others"},
    ]
    
    default_password = "Mind@2026"
    
    for admin_data in admins:
        user, created = User.objects.update_or_create(
            username=admin_data["username"],
            defaults={
                "first_name": admin_data["name"],
                "role": admin_data["role"],
                "gender": admin_data["gender"],
                "department": admin_data["dept"],
                "tenant": tenant,
            }
        )
        if created:
            user.set_password(default_password)
            user.save()
            print(f"Created/Updated: {admin_data['username']} - {admin_data['role']}")
        else:
            print(f"Updated: {admin_data['username']}")

if __name__ == "__main__":
    seed_admins()
