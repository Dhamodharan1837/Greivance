import requests
import json

def test_login_api():
    url = "http://localhost:8000/api/auth/login/"
    payload = {
        "username": "student_demo",
        "password": "sgrp_pass_2026"
    }
    headers = {
        'Content-Type': 'application/json'
    }
    
    print(f"Testing POST {url}...")
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Successfully logged in!")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Failed to log in: {response.text}")
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    test_login_api()
