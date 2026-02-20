import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

from django.contrib.auth import get_user_model
from grievances.models import Grievance, StatusLog

User = get_user_model()

def cleanup():
    # Identify demo students
    demo_usernames = ['student_demo']
    
    # We also want to keep only numeric usernames for students (registered ones)
    # and the official staff roles
    official_staff = ['superadmin', 'uni_admin', 'head_it', 'officer_smith']
    
    users_to_delete = User.objects.filter(
        username__in=demo_usernames
    ) | User.objects.filter(
        role='student'
    ).exclude(
        username__regex=r'^\d+$'
    ).exclude(
        username__in=official_staff
    )

    count = users_to_delete.count()
    print(f"Found {count} demo/non-registered users to delete.")
    
    for user in users_to_delete:
        print(f"Deleting user: {user.username} ({user.first_name})")
        # Grievances and other related data should be handled by CASCADE usually, 
        # but let's be explicit if needed or just let Django handle it.
        user.delete()

    print("Cleanup complete.")

if __name__ == "__main__":
    cleanup()
