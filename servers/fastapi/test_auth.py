"""
Test script for authentication endpoints
Run this after starting the server: python server.py --port 8000 --reload false
"""
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def test_signup():
    print_section("1. Testing SIGNUP endpoint")
    data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "phone_number": "1234567890"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 201:
            result = response.json()
            print(f"[SUCCESS] Signup successful!")
            print(f"   User ID: {result.get('user_id')}")
            print(f"   Email: {result.get('email')}")
            print(f"   Token: {result.get('access_token')[:50]}...")
            return result.get('access_token')
        else:
            print(f"[FAILED] Signup failed: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Make sure the server is running on port 8000")
        print("   Start the server with: cd servers/fastapi && python server.py --port 8000 --reload false")
        return None
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return None

def test_login():
    print_section("2. Testing LOGIN endpoint")
    data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/v1/users/login", json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS] Login successful!")
            print(f"   User ID: {result.get('user_id')}")
            print(f"   Email: {result.get('email')}")
            print(f"   Token: {result.get('access_token')[:50]}...")
            return result.get('access_token')
        else:
            print(f"[FAILED] Login failed: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Make sure the server is running on port 8000")
        return None
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return None

def test_get_me(token):
    print_section("3. Testing /me endpoint (Protected)")
    if not token:
        print("[SKIP] No token available, skipping test")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS] Get current user successful!")
            print(f"   User ID: {result.get('id')}")
            print(f"   Email: {result.get('email')}")
            print(f"   Phone: {result.get('phone_number')}")
            print(f"   Active: {result.get('is_active')}")
        else:
            print(f"[FAILED] Get user failed: {response.text}")
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Make sure the server is running on port 8000")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

def test_get_me_without_token():
    print_section("4. Testing /me endpoint WITHOUT token (Should fail)")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/users/me")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 401:
            print(f"[SUCCESS] Correctly rejected request without token")
            print(f"   Response: {response.text[:200]}")
        else:
            print(f"[FAILED] Unexpected status code: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Make sure the server is running on port 8000")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

def test_invalid_login():
    print_section("5. Testing LOGIN with wrong password (Should fail)")
    data = {
        "email": "test@example.com",
        "password": "wrongpassword"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/v1/users/login", json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 401:
            print(f"[SUCCESS] Correctly rejected invalid credentials")
        else:
            print(f"[FAILED] Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Make sure the server is running on port 8000")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("AUTHENTICATION ENDPOINTS TEST")
    print("=" * 60)
    print("\nMake sure the server is running:")
    print("  cd servers/fastapi")
    print("  python server.py --port 8000 --reload false")
    print("\nWaiting 2 seconds for server check...")
    time.sleep(2)
    
    # Test signup
    token = test_signup()
    
    # Test login
    login_token = test_login()
    token = login_token or token
    
    # Test protected endpoint
    test_get_me(token)
    
    # Test without token
    test_get_me_without_token()
    
    # Test invalid login
    test_invalid_login()
    
    print_section("TESTING COMPLETE")
    print("\n[COMPLETE] All tests completed!")

