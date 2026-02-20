import os
import django
from django.contrib.auth import authenticate

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

def test_auth():
    credentials = [
        ('student_demo', 'sgrp_pass_2026'),
        ('officer_smith', 'sgrp_pass_2026'),
        ('head_it', 'sgrp_pass_2026'),
    ]
    
    print("Testing Authentication via Django authenticate()...")
    for username, password in credentials:
        user = authenticate(username=username, password=password)
        if user:
            print(f"[SUCCESS] {username} authenticated successfully. Role: {user.role}")
        else:
            print(f"[FAILURE] {username} failed to authenticate.")
            from django.contrib.auth import get_user_model
            U = get_user_model()
            u_obj = U.objects.filter(username=username).first()
            if u_obj:
                print(f"  - User exists. Active: {u_obj.is_active}. Role: {u_obj.role}")
            else:
                print(f"  - User DOES NOT EXIST in database.")

if __name__ == "__main__":
    test_auth()
