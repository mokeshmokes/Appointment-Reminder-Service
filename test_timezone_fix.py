#!/usr/bin/env python3
"""
Test script to verify timezone display fix in Admin Dashboard.

This script:
1. Creates a test appointment with a specific time
2. Checks the API response format
3. Provides instructions for manual verification in browser
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_timezone_display():
    print("🕐 Testing Timezone Display Fix")
    print("=" * 50)
    
    # 1. Create test user
    print("1. Creating test user...")
    user_data = {
        "name": "Timezone Test User",
        "email": "timezone@example.com",
        "phone": "+919876543213",
        "preference": "email"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 201:
            user = response.json()
            print(f"   ✅ User created: ID {user['id']}")
        else:
            print(f"   ❌ Failed to create user: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating user: {e}")
        return
    
    # 2. Create appointment with specific time for testing
    print("2. Creating test appointment...")
    
    # Create appointment for 7:40 PM local time (example from the issue)
    # We'll use a specific UTC time that should convert to a known local time
    test_time = datetime.now() + timedelta(hours=2)
    appointment_data = {
        "user_id": user["id"],
        "appointment_time": test_time.isoformat(),
        "status": "scheduled"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
        if response.status_code == 201:
            appointment = response.json()
            print(f"   ✅ Appointment created: ID {appointment['id']}")
            print(f"   📅 Stored time (UTC): {appointment['appointment_time']}")
        else:
            print(f"   ❌ Failed to create appointment: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating appointment: {e}")
        return
    
    # 3. Fetch appointments to see API format
    print("3. Fetching appointments from API...")
    try:
        response = requests.get(f"{BASE_URL}/appointments/")
        if response.status_code == 200:
            appointments = response.json()
            test_appt = next((a for a in appointments if a['id'] == appointment['id']), None)
            if test_appt:
                print(f"   📋 API returns: {test_appt['appointment_time']}")
                print(f"   🕐 This should display as local time in both:")
                print(f"      - My Appointments page")
                print(f"      - Admin Dashboard")
        else:
            print(f"   ❌ Failed to fetch appointments: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error fetching appointments: {e}")
    
    # 4. Manual verification instructions
    print("\n📋 MANUAL VERIFICATION STEPS:")
    print("=" * 50)
    print("1. Open your browser and navigate to:")
    print("   - My Appointments: http://localhost:5173/")
    print("   - Admin Dashboard: http://localhost:5173/admin")
    print()
    print("2. Check the appointment time display:")
    print(f"   - Look for Appointment #{appointment['id']}")
    print("   - Both pages should show the SAME local time")
    print("   - Time should match your browser's timezone")
    print()
    print("3. Expected behavior:")
    print("   ✅ My Appointments: Shows correct local time")
    print("   ✅ Admin Dashboard: Shows SAME local time (FIXED)")
    print("   ❌ Before fix: Admin showed different (UTC) time")
    print()
    print("4. Test different timezones (optional):")
    print("   - Change your system timezone")
    print("   - Refresh both pages")
    print("   - Times should update to new timezone")
    
    # 5. Cleanup
    print(f"\n🧹 Cleanup: Deleting test user {user['id']}...")
    try:
        requests.delete(f"{BASE_URL}/users/{user['id']}")
        print("   ✅ Test data cleaned up")
    except:
        print("   ⚠️  Manual cleanup may be needed")
    
    print("\n🎉 Timezone test setup completed!")
    print("Please verify manually in the browser as described above.")

if __name__ == "__main__":
    test_timezone_display()