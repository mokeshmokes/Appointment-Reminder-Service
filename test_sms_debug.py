#!/usr/bin/env python3
"""
Debug script to identify SMS sending issue.

This script will:
1. Check what's stored in user.phone field
2. Test SMS service with different inputs
3. Identify where the user name is being used instead of phone number
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def debug_sms_issue():
    print("🔍 Debugging SMS Sending Issue")
    print("=" * 50)
    
    # 1. Check existing users and their phone numbers
    print("1. Checking existing users and their phone data...")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        if response.status_code == 200:
            users = response.json()
            print(f"   Found {len(users)} users:")
            
            for user in users:
                print(f"   User ID {user['id']}:")
                print(f"     Name: {user['name']}")
                print(f"     Phone: {user.get('phone', 'NOT SET')}")
                print(f"     Preference: {user.get('preference', 'NOT SET')}")
                
                # Check if phone field contains name instead of number
                phone = user.get('phone', '')
                if phone and not any(char.isdigit() for char in phone):
                    print(f"     ⚠️  WARNING: Phone field contains non-numeric data: '{phone}'")
                elif phone and phone.isalpha():
                    print(f"     ❌ ERROR: Phone field contains name instead of number: '{phone}'")
                print()
        else:
            print(f"   ❌ Failed to get users: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting users: {e}")
    
    # 2. Create a test user with proper phone number
    print("2. Creating test user with proper phone number...")
    user_data = {
        "name": "SMS Test User",
        "email": "smstest@example.com",
        "phone": "+919876543214",  # Proper phone number
        "preference": "sms"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 201:
            user = response.json()
            print(f"   ✅ Test user created: ID {user['id']}")
            print(f"   📱 Phone stored as: '{user['phone']}'")
        else:
            print(f"   ❌ Failed to create test user: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except Exception as e:
        print(f"   ❌ Error creating test user: {e}")
        return
    
    # 3. Create appointment and trigger SMS
    print("3. Creating appointment and testing SMS...")
    appointment_time = datetime.now() + timedelta(hours=2)
    appointment_data = {
        "user_id": user["id"],
        "appointment_time": appointment_time.isoformat(),
        "status": "scheduled"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
        if response.status_code == 201:
            appointment = response.json()
            print(f"   ✅ Appointment created: ID {appointment['id']}")
            
            # Trigger manual reminder to test SMS
            print("   🔔 Triggering manual SMS reminder...")
            response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ SMS trigger successful: {result['message']}")
            else:
                print(f"   ❌ SMS trigger failed: {response.status_code}")
                print(f"   Error details: {response.text}")
                
                # This will help us see the exact error message
                try:
                    error_data = response.json()
                    print(f"   Error detail: {error_data.get('detail', 'No detail')}")
                except:
                    pass
        else:
            print(f"   ❌ Failed to create appointment: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error in appointment/SMS test: {e}")
    
    # 4. Check for users with problematic phone data
    print("4. Checking for data corruption issues...")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        if response.status_code == 200:
            users = response.json()
            problematic_users = []
            
            for user in users:
                phone = user.get('phone', '')
                if phone:
                    # Check if phone contains only letters (likely a name)
                    if phone.isalpha():
                        problematic_users.append({
                            'id': user['id'],
                            'name': user['name'],
                            'phone': phone,
                            'issue': 'Phone field contains name instead of number'
                        })
                    # Check if phone contains spaces and letters (likely a name)
                    elif ' ' in phone and any(c.isalpha() for c in phone):
                        problematic_users.append({
                            'id': user['id'],
                            'name': user['name'],
                            'phone': phone,
                            'issue': 'Phone field contains name-like data'
                        })
            
            if problematic_users:
                print(f"   ❌ Found {len(problematic_users)} users with problematic phone data:")
                for user in problematic_users:
                    print(f"     User ID {user['id']} ({user['name']}): '{user['phone']}' - {user['issue']}")
            else:
                print("   ✅ No obvious phone data corruption found")
                
    except Exception as e:
        print(f"   ❌ Error checking for data issues: {e}")
    
    # 5. Cleanup
    print(f"\n🧹 Cleaning up test user {user['id']}...")
    try:
        requests.delete(f"{BASE_URL}/users/{user['id']}")
        print("   ✅ Test data cleaned up")
    except:
        print("   ⚠️  Manual cleanup may be needed")
    
    print("\n📋 DEBUGGING SUMMARY:")
    print("=" * 50)
    print("1. Check the output above for users with phone field containing names")
    print("2. If found, the issue is data corruption in the database")
    print("3. If not found, the issue might be in the SMS service error handling")
    print("4. Look for any ❌ ERROR messages in the user phone data")

if __name__ == "__main__":
    debug_sms_issue()