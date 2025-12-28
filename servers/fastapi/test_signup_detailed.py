"""Detailed test to see the actual error"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("Testing signup with detailed error reporting...")
print("=" * 60)

data = {
    "email": "test@example.com",
    "password": "testpassword123",
    "phone_number": "1234567890"
}

try:
    response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Text: {response.text}")
    
    if response.status_code == 201:
        print("\n[SUCCESS] Signup worked!")
        result = response.json()
        print(f"Token: {result.get('access_token')[:50]}...")
    else:
        print(f"\n[ERROR] Signup failed")
        try:
            error_detail = response.json()
            print(f"Error details: {json.dumps(error_detail, indent=2)}")
        except:
            print(f"Raw response: {response.text}")
            
except Exception as e:
    print(f"[EXCEPTION] {type(e).__name__}: {e}")

