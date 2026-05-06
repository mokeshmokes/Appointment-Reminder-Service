"""
Simple test script to verify admin authentication works.
Run this to test the admin login endpoint.
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_admin_auth():
    """Test admin authentication endpoints"""
    
    print("🔐 Testing Admin Authentication...")
    
    # Test valid login
    try:
        print("\n✅ Testing valid login...")
        response = requests.post(f"{BASE_URL}/admin/login", json={
            "username": "admin",
            "password": "admin123"
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Success: {data['success']}")
            print(f"   Message: {data['message']}")
            print(f"   Authenticated: {data['authenticated']}")
        else:
            print(f"❌ Valid login failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Valid login error: {e}")
    
    # Test invalid login
    try:
        print("\n❌ Testing invalid login...")
        response = requests.post(f"{BASE_URL}/admin/login", json={
            "username": "admin",
            "password": "wrongpassword"
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Success: {data['success']}")
            print(f"   Message: {data['message']}")
            print(f"   Authenticated: {data['authenticated']}")
        else:
            print(f"❌ Invalid login test failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Invalid login error: {e}")
    
    # Test logout
    try:
        print("\n🚪 Testing logout...")
        response = requests.post(f"{BASE_URL}/admin/logout")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Success: {data['success']}")
            print(f"   Message: {data['message']}")
        else:
            print(f"❌ Logout failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Logout error: {e}")
    
    # Test verify
    try:
        print("\n🔍 Testing verify...")
        response = requests.get(f"{BASE_URL}/admin/verify")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Success: {data['success']}")
            print(f"   Message: {data['message']}")
        else:
            print(f"❌ Verify failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Verify error: {e}")

if __name__ == "__main__":
    print("🚀 Admin Authentication Test")
    print("=" * 50)
    print("Make sure the FastAPI server is running:")
    print("uvicorn main:app --reload")
    print("=" * 50)
    
    test_admin_auth()
    
    print("\n✅ Test completed!")
    print("\nCredentials for testing:")
    print("Username: admin")
    print("Password: admin123")
    print(f"\nLogin URL: {BASE_URL}/admin/login")