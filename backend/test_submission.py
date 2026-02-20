import requests
import json

def test_submission():
    login_url = "http://localhost:8000/api/auth/login/"
    payload = {
        "username": "student_demo",
        "password": "sgrp_pass_2026"
    }
    
    print("Logging in...")
    try:
        r = requests.post(login_url, json=payload)
        r.raise_for_status()
        token = r.json()['access']
        print("Login success.")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

    sub_url = "http://localhost:8000/api/grievances/submit/"
    
    # Test 2: Anonymous Submission
    case2 = {
        "title": "Test Anonymous Grievance",
        "description": "Anonymous test.",
        "category": "hostel",
        "identity_mode": "anonymous",
        "is_sensitive": True,
        "preferred_handler_gender": "female"
    }
    
    print("\nTesting POST /api/grievances/submit/ (Anonymous)...")
    try:
        res = requests.post(sub_url, json=case2) # No headers for anonymous
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
    except Exception as e:
        print(f"Connection error: {e}")

    # Test 3: Sensitive + Accused Officer
    from django.contrib.auth import get_user_model
    # We'll just use a mock ID or find an officer
    case3 = {
        "title": "Test Sensitive with Accused",
        "description": "Checking COI detection.",
        "category": "harassment",
        "identity_mode": "identified",
        "is_sensitive": True,
        "accused_officer": 1 # Assuming ID 1 exists
    }
    
    print("\nTesting POST /api/grievances/submit/ (Sensitive + Accused)...")
    try:
        res = requests.post(sub_url, json=case3, headers=headers)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    test_submission()
