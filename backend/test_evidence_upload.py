import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_submission():
    # 1. Login to get token
    login_data = {
        "username": "student_demo",
        "password": "sgrp_pass_2026"
    }
    # Wait, I deleted student_demo. Let's use head_it or another student if exists.
    # Looking at my earlier script, I kept numeric ones.
    # Let me try head_it (dept_head) just to see if the API works.
    login_data = {
        "username": "head_it",
        "password": "sgrp_pass_2026"
    }

    print("Logging in...")
    res = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
    if res.status_code != 200:
        print(f"Login failed: {res.text}")
        return
    
    auth_data = res.json()
    access_token = auth_data['access']
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Submit grievance
    payload = {
        "title": "Test Evidence Bug",
        "description": "Debugging 400 error on upload",
        "category": "academic",
        "identity_mode": "identified"
    }
    print("Submitting grievance...")
    res = requests.post(f"{BASE_URL}/grievances/submit/", json=payload, headers=headers)
    if res.status_code != 201:
        print(f"Submission failed: {res.text}")
        return
    
    g_data = res.json()
    g_id = g_data['grievance_id']
    print(f"Grievance created: {g_id}")

    # 3. Upload evidence
    print("Uploading evidence...")
    files = {'file': ('test.pdf', b'%PDF-1.4 test content', 'application/pdf')}
    res = requests.post(f"{BASE_URL}/grievances/{g_id}/evidence/", files=files, headers=headers)
    
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")

if __name__ == "__main__":
    test_submission()
