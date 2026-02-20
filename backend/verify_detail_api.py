import requests
import json

def verify_detail_api():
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

    # Get first grievance ID
    list_url = "http://localhost:8000/api/grievances/"
    try:
        res = requests.get(list_url, headers=headers)
        data = res.json()
        results = data.get('results', [])
        if not results:
            print("No grievances found.")
            return
        g_id = results[0]['grievance_id']
        print(f"Testing Detail for: {g_id}")
    except Exception as e:
        print(f"Failed to get list: {e}")
        return

    detail_url = f"http://localhost:8000/api/grievances/{g_id}/"
    try:
        res = requests.get(detail_url, headers=headers)
        print(f"Status: {res.status_code}")
        logs = res.json().get('status_logs', [])
        print(f"Status Logs type: {type(logs)}")
        if logs:
            print(f"First Log Sample: {json.dumps(logs[0], indent=2)}")
        else:
            print("No status logs returned.")
    except Exception as e:
        print(f"Detail request failed: {e}")

if __name__ == "__main__":
    verify_detail_api()
