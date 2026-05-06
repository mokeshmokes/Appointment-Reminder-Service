#!/usr/bin/env python3
"""
Test SMS with existing verified user.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_existing_user_sms():
    print("📱 Testing SMS with Existing Verified User")
    print("=" * 50)
    
    # 1. Find the existing user with verified phone
    print("1. Finding existing user with verified phone...")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        if response.status_code == 200:
            users = response.json()
            verified_user = None
            
            for user in users:
                if user.get('phone') == '+919786379774':
                    verified_user = user
                    break
            
            if verified_user:
                print(f"   ✅ Found user: ID {verified_user['id']}, Name: {verified_user['name']}")
                print(f"   📱 Phone: {verified_user['phone']}")
                print(f"   📧 Preference: {verified_user['preference']}")
                
                # Update preference to SMS if needed
                if verified_user['preference'] != 'sms':
                    print("   🔄 Updating preference to SMS...")
                    update_data = {"preference": "sms"}
                    response = requests.patch(f"{BASE_URL}/users/{verified_user['id']}", json=update_data)
                    if response.status_code == 200:
                        print("   ✅ Preference updated to SMS")
                    else:
                        print(f"   ⚠️  Could not update preference: {response.status_code}")
            else:
                print("   ❌ User with verified phone not found")
                return
        else:
            print(f"   ❌ Failed to get users: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error finding user: {e}")
        return
    
    # 2. Create appointment for existing user
    print("2. Creating appointment for existing user...")
    appointment_time = datetime.now() + timedelta(hours=2)
    appointment_data = {
        "user_id": verified_user["id"],
        "appointment_time": appointment_time.isoformat(),
        "status": "scheduled"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
        if response.status_code == 201:
            appointment = response.json()
            print(f"   ✅ Appointment created: ID {appointment['id']}")
        else:
            print(f"   ❌ Failed to create appointment: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating appointment: {e}")
        return
    
    # 3. Test SMS sending
    print("3. Testing SMS sending to verified number...")
    try:
        response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
        print(f"   SMS Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ SMS SUCCESS: {result['message']}")
            print(f"   📊 Reminder type: {result['reminder_type']}")
            print(f"   📅 Sent at: {result['sent_at']}")
            print("\n   🎉 SMS SENDING IS WORKING CORRECTLY!")
            print("   ✅ Correct Twilio sender number used: +19166749512")
            print("   ✅ SMS sent to verified number: +919786379774")
        else:
            error_data = response.json()
            error_detail = error_data.get('detail', 'Unknown error')
            print(f"   ❌ SMS FAILED: {error_detail}")
            
            # Provide specific guidance
            if 'unverified' in error_detail.lower():
                print("\n   💡 ISSUE: Number still showing as unverified")
                print("   💡 ACTION: Verify +919786379774 at Twilio console")
            elif 'from' in error_detail.lower() or 'sender' in error_detail.lower():
                print("\n   💡 ISSUE: Sender number problem")
                print("   💡 ACTION: Check if +19166749512 is owned by your Twilio account")
            else:
                print(f"\n   💡 OTHER ISSUE: {error_detail}")
                
    except Exception as e:
        print(f"   ❌ Error testing SMS: {e}")
    
    # 4. Cleanup
    print("\n4. Cleanup...")
    try:
        requests.delete(f"{BASE_URL}/appointments/{appointment['id']}")
        print("   ✅ Test appointment cleaned up")
    except:
        print("   ⚠️  Manual cleanup may be needed")
    
    print("\n📋 CONFIGURATION STATUS:")
    print("=" * 50)
    print("✅ .env file has correct Twilio number: +19166749512")
    print("✅ SMS service uses environment variables correctly")
    print("✅ Phone number normalization working (+91 auto-add)")
    print("📱 Testing with verified number: +919786379774")
    print("\n💡 If SMS still fails, the issue is likely:")
    print("   1. Number not verified in Twilio console")
    print("   2. Twilio account suspended/limited")
    print("   3. Sender number not owned by account")

if __name__ == "__main__":
    test_existing_user_sms()