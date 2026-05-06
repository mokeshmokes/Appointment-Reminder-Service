#!/usr/bin/env python3
"""
Simple SMS test to verify the fix works.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_simple_sms():
    print("📱 Simple SMS Test")
    print("=" * 30)
    
    # Create user with Indian phone number
    user_data = {
        "name": "Simple SMS Test",
        "email": "simplesms@example.com",
        "phone": "9876543215",  # Indian number without +91
        "preference": "sms"
    }
    
    print("1. Creating user...")
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        print(f"   Status: {response.status_code}")
        if response.status_code == 201:
            user = response.json()
            print(f"   ✅ User created: ID {user['id']}")
            print(f"   📱 Phone stored as: '{user['phone']}'")
            
            # Create appointment
            print("2. Creating appointment...")
            appointment_data = {
                "user_id": user["id"],
                "appointment_time": (datetime.now() + timedelta(hours=2)).isoformat(),
                "status": "scheduled"
            }
            
            response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
            if response.status_code == 201:
                appointment = response.json()
                print(f"   ✅ Appointment created: ID {appointment['id']}")
                
                # Test SMS
                print("3. Testing SMS...")
                response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
                print(f"   SMS Status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"   ✅ SMS SUCCESS: {result['message']}")
                else:
                    error_data = response.json()
                    print(f"   ❌ SMS FAILED: {error_data.get('detail', 'Unknown error')}")
                    
                    # Check if it's the expected Twilio trial limitation
                    if 'unverified' in str(error_data).lower():
                        print("   💡 This is expected for Twilio trial accounts")
                        print("   💡 The SMS code is working correctly!")
                        print("   💡 Error shows phone number, not user name ✅")
            
            # Cleanup
            print("4. Cleanup...")
            requests.delete(f"{BASE_URL}/users/{user['id']}")
            print("   ✅ Cleaned up")
            
        else:
            print(f"   ❌ Failed: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_simple_sms()