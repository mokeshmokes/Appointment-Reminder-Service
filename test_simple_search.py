#!/usr/bin/env python3
"""
Simple test to create a few appointments for testing search functionality.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def create_simple_test_data():
    print("🧪 Creating Simple Test Data for Search & Filter")
    print("=" * 50)
    
    # 1. Get existing users
    print("1. Getting existing users...")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        if response.status_code == 200:
            users = response.json()
            print(f"   ✅ Found {len(users)} existing users")
            
            if len(users) < 2:
                print("   ⚠️  Need at least 2 users for testing")
                return
                
        else:
            print(f"   ❌ Failed to get users: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error getting users: {e}")
        return
    
    # 2. Create a few test appointments with different dates
    print("2. Creating test appointments...")
    
    now = datetime.now()
    
    # Create appointments for testing
    test_appointments = [
        {"user": users[0], "time": now + timedelta(hours=2), "status": "scheduled", "desc": "Today upcoming"},
        {"user": users[1] if len(users) > 1 else users[0], "time": now + timedelta(days=1), "status": "scheduled", "desc": "Tomorrow"},
        {"user": users[0], "time": now - timedelta(days=1), "status": "scheduled", "desc": "Yesterday"},
    ]
    
    created_count = 0
    
    for i, appt_data in enumerate(test_appointments):
        appointment_data = {
            "user_id": appt_data["user"]["id"],
            "appointment_time": appt_data["time"].isoformat(),
            "status": appt_data["status"]
        }
        
        try:
            response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
            if response.status_code == 201:
                appointment = response.json()
                created_count += 1
                print(f"   ✅ Created: {appt_data['desc']} for {appt_data['user']['name']} (ID: {appointment['id']})")
            else:
                print(f"   ❌ Failed to create appointment: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error creating appointment: {e}")
    
    # 3. Trigger one reminder
    print("3. Triggering one reminder for testing...")
    try:
        response = requests.get(f"{BASE_URL}/appointments/")
        if response.status_code == 200:
            appointments = response.json()
            if appointments:
                # Trigger reminder for the first appointment
                test_appt = appointments[0]
                response = requests.post(f"{BASE_URL}/appointments/{test_appt['id']}/trigger-reminder")
                if response.status_code == 200:
                    result = response.json()
                    print(f"   ✅ Reminder triggered for appointment {test_appt['id']}: {result['reminder_type']}")
                else:
                    print(f"   ⚠️  Reminder failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error triggering reminder: {e}")
    
    print(f"\n📊 Summary:")
    print(f"   👥 Using {len(users)} existing users")
    print(f"   📅 Created {created_count} test appointments")
    print(f"   🔔 Triggered 1 reminder")
    
    print(f"\n🎯 Test the Search & Filter System:")
    print(f"   1. Open Admin Dashboard → Appointments tab")
    print(f"   2. Try searching for user names:")
    for user in users[:3]:  # Show first 3 users
        print(f"      - Search '{user['name']}' → Should find their appointments")
    print(f"   3. Try date filters:")
    print(f"      - 'Today' → Should show today's appointments")
    print(f"      - 'Upcoming' → Should show future appointments")
    print(f"      - 'Past' → Should show past appointments")
    print(f"   4. Try status filters:")
    print(f"      - 'Reminded' → Should show appointments with reminders sent")
    print(f"      - 'Pending' → Should show appointments without reminders")
    
    print(f"\n✅ Test data ready! Open the Admin Dashboard to test.")

if __name__ == "__main__":
    create_simple_test_data()