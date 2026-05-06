#!/usr/bin/env python3
"""
Test script to verify cascade delete functionality works correctly.

This script:
1. Creates a test user and appointment
2. Triggers a reminder to create notification logs
3. Tests deleting appointment (should cascade delete notification logs)
4. Tests deleting user (should cascade delete appointments and notification logs)
5. Verifies no orphaned records remain
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_cascade_delete():
    print("🧪 Testing Cascade Delete Functionality")
    print("=" * 60)
    
    # 1. Create test user
    print("1. Creating test user...")
    user_data = {
        "name": "Delete Test User",
        "email": "deletetest@example.com",
        "phone": "+919876543212",
        "preference": "email"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 201:
            user = response.json()
            print(f"   ✅ User created: ID {user['id']}, Name: {user['name']}")
        else:
            print(f"   ❌ Failed to create user: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating user: {e}")
        return
    
    # 2. Create test appointment
    print("2. Creating test appointment...")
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
        else:
            print(f"   ❌ Failed to create appointment: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating appointment: {e}")
        return
    
    # 3. Trigger reminder to create notification logs
    print("3. Triggering reminder to create notification logs...")
    try:
        response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Reminder triggered: {result['message']}")
        else:
            print(f"   ❌ Failed to trigger reminder: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error triggering reminder: {e}")
    
    # 4. Verify notification logs exist
    print("4. Verifying notification logs exist...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/", params={"user_id": user["id"]})
        if response.status_code == 200:
            logs_before = response.json()
            print(f"   ✅ Found {len(logs_before)} notification logs for user {user['id']}")
        else:
            print(f"   ❌ Failed to get logs: {response.status_code}")
            logs_before = []
    except Exception as e:
        print(f"   ❌ Error getting logs: {e}")
        logs_before = []
    
    # 5. Test appointment deletion (should cascade delete notification logs)
    print("5. Testing appointment deletion...")
    try:
        response = requests.delete(f"{BASE_URL}/appointments/{appointment['id']}")
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Appointment deleted: {result['message']}")
            if 'deleted_notification_logs' in result:
                print(f"   📋 Cascade deleted {result['deleted_notification_logs']} notification logs")
        else:
            print(f"   ❌ Failed to delete appointment: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error deleting appointment: {e}")
    
    # 6. Verify notification logs were cascade deleted
    print("6. Verifying notification logs were cascade deleted...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/", params={"user_id": user["id"]})
        if response.status_code == 200:
            logs_after = response.json()
            print(f"   ✅ Found {len(logs_after)} notification logs after appointment deletion")
            if len(logs_after) == 0:
                print("   🎉 SUCCESS: All notification logs were properly cascade deleted!")
            else:
                print("   ⚠️  WARNING: Some notification logs still exist")
        else:
            print(f"   ❌ Failed to get logs: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting logs: {e}")
    
    # 7. Create another appointment and notification log for user deletion test
    print("7. Creating another appointment for user deletion test...")
    try:
        response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
        if response.status_code == 201:
            appointment2 = response.json()
            print(f"   ✅ Second appointment created: ID {appointment2['id']}")
            
            # Trigger reminder
            response = requests.post(f"{BASE_URL}/appointments/{appointment2['id']}/trigger-reminder")
            if response.status_code == 200:
                print("   ✅ Second reminder triggered")
        else:
            print(f"   ❌ Failed to create second appointment: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error creating second appointment: {e}")
    
    # 8. Test user deletion (should cascade delete appointments and notification logs)
    print("8. Testing user deletion...")
    try:
        response = requests.delete(f"{BASE_URL}/users/{user['id']}")
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ User deleted: {result['message']}")
            if 'deleted_appointments' in result:
                print(f"   📋 Cascade deleted {result['deleted_appointments']} appointments")
            if 'deleted_notification_logs' in result:
                print(f"   📋 Cascade deleted {result['deleted_notification_logs']} notification logs")
        else:
            print(f"   ❌ Failed to delete user: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error deleting user: {e}")
    
    # 9. Final verification - check for any orphaned records
    print("9. Final verification - checking for orphaned records...")
    try:
        # Check appointments
        response = requests.get(f"{BASE_URL}/appointments/")
        if response.status_code == 200:
            appointments = response.json()
            orphaned_appointments = [a for a in appointments if a['user_id'] == user['id']]
            print(f"   📋 Orphaned appointments for deleted user: {len(orphaned_appointments)}")
        
        # Check notification logs
        response = requests.get(f"{BASE_URL}/notification-logs/", params={"user_id": user["id"]})
        if response.status_code == 200:
            logs = response.json()
            print(f"   📋 Orphaned notification logs for deleted user: {len(logs)}")
            
            if len(orphaned_appointments) == 0 and len(logs) == 0:
                print("   🎉 SUCCESS: No orphaned records found! Cascade delete working perfectly!")
            else:
                print("   ⚠️  WARNING: Found orphaned records")
        
    except Exception as e:
        print(f"   ❌ Error in final verification: {e}")
    
    print("\n🎉 Cascade delete test completed!")

if __name__ == "__main__":
    test_cascade_delete()