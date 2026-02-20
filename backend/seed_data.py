import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

from django.contrib.auth import get_user_model
from tenants.models import UniversityTenant

User = get_user_model()

def seed():
    print("Seeding database for Hackathon MVP...")
    
    # 1. Create Tenant
    tenant, created = UniversityTenant.objects.get_or_create(
        name="Global Hackathon University",
        domain="hackathon.edu"
    )
    if created:
        print(f"Created Tenant: {tenant.name}")

    # 2. Define Users (Consolidated Roles Only)
    users_to_create = [
        # role, username, password, department
        ('dept_head', 'head_it', 'sgrp_pass_2026', 'academic'),
        ('officer', 'officer_smith', 'sgrp_pass_2026', 'academic'),
        ('student', 'student_demo', 'sgrp_pass_2026', 'academic'),
    ]

    valid_roles = [User.ROLE_STUDENT, User.ROLE_OFFICER, User.ROLE_DEPT_HEAD]

    for role, username, password, dept in users_to_create:
        if role not in valid_roles:
            print(f"Skipping user {username}: role '{role}' is no longer supported.")
            continue
            
        user_obj = User.objects.filter(username=username).first()
        if not user_obj:
            user_obj = User.objects.create_user(
                username=username,
                password=password,
                role=role,
                department=dept,
                tenant=tenant,
                first_name=role.replace('_', ' ').title(),
                email=f"{username}@hackathon.edu"
            )
            print(f"Created User: {username} ({role})")
        else:
            # Sync existing user
            user_obj.set_password(password)
            user_obj.role = role
            user_obj.tenant = tenant
            user_obj.department = dept
            user_obj.save()
            print(f"Updated/Synced existing User: {username} ({role})")

    print("\n--- TEST CREDENTIALS (PASSWORD: sgrp_pass_2026) ---")
    for role, username, _, _ in users_to_create:
        print(f"Role: {role:15} | Username: {username}")
    print("--------------------------------------------------")

if __name__ == "__main__":
    seed()
