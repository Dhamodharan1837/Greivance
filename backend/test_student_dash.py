import requests
import json

def test_student_endpoints():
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

    endpoints = [
        "/api/grievances/",
        "/api/grievances/dashboard/student/"
    ]

    for ep in endpoints:
        print(f"\nTesting GET {ep}...")
        try:
            res = requests.get(f"http://localhost:8000{ep}", headers=headers)
            print(f"Status: {res.status_code}")
            if res.status_code == 200:
                print("Success.")
                # print(res.json())
            else:
                print(f"FAILED: {res.text}")
        except Exception as e:
            print(f"Connection error: {e}")

if __name__ == "__main__":
    test_student_endpoints()
