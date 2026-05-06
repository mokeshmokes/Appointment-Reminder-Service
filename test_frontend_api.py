#!/usr/bin/env python3
"""
Test script to verify frontend API functions work correctly.
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_frontend_apis():
    print("🧪 Testing Frontend API Functions")
    print("=" * 50)
    
    # Test notification logs endpoint (used by frontend)
    print("1. Testing GET /notification-logs/ (frontend API)...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/", params={
            "limit": 50,
            "skip": 0
        })
        if response.status_code == 200:
            logs = response.json()
            print(f"   ✅ API working: Retrieved {len(logs)} logs")
        else:
            print(f"   ❌ API failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test notification stats endpoint
    print("2. Testing GET /notification-logs/stats (frontend API)...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ API working: {stats}")
        else:
            print(f"   ❌ API failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test with filters (as frontend would use)
    print("3. Testing filtered notification logs...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/", params={
            "notification_type": "email",
            "status": "success",
            "limit": 10
        })
        if response.status_code == 200:
            logs = response.json()
            print(f"   ✅ Filtered API working: Retrieved {len(logs)} email success logs")
        else:
            print(f"   ❌ Filtered API failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n🎉 Frontend API test completed!")

if __name__ == "__main__":
    test_frontend_apis()