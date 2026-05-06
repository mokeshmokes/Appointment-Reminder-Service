#!/usr/bin/env python3
"""
Test script to create sample data for testing the search and filter system.

This script creates:
1. Multiple users with different names and phone numbers
2. Multiple appointments with different statuses and reminder types
3. Appointments at different dates (today, upcoming, past)
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def create_test_data():
    print("🧪 Creating Test Data for Search & Filter System")
    print("=" * 60)
    
    # Test users data
    test_users = [
        {"name": "John Doe", "email": "john@example.com", "phone": "+919876543210", "preference": "email"},
        {"name": "Jane Smith", "email": "jane@example.com", "phone": "+919876543211", "preference": "sms"},
        {"name": "Bob Johnson", "email": "bob@example.com", "phone": "+919876543212", "preference": "whatsapp"},
        {"name": "Alice Brown", "email": "alice@example.com", "phone": "+919876543213", "preference": "email"},
        {"name": "Charlie Wilson", "email": "charlie@example.com", "phone": "+919876543214", "preference": "sms"},
    ]
    
    created_users = []
    
    # 1. Create test users
    print("1. Creating test users...")
    for i, user_data in enumerate(test_users):
        try:
            response = requests.post(f"{BASE_URL}/users/", json=user_data)
            if response.status_code == 201:
                user = response.json()
                created_users.append(user)
                print(f"   ✅ User {i+1}: {user['name']} (ID: {user['id']})")
            else:
                print(f"   ❌ Failed to create user {user_data['name']}: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error creating user {user_data['name']}: {e}")
    
    if not created_users:
        print("❌ No users created, cannot create appointments")
        return
    
    # 2. Create test appointments with different scenarios
    print("\n2. Creating test appointments...")
    
    now = datetime.now()
    
    # Different appointment scenarios
    appointment_scenarios = [
        # Today appointments
        {"user": created_users[0], "time": now.replace(hour=14, minute=0), "status": "scheduled", "description": "Today scheduled"},
        {"user": created_users[1], "time": now.replace(hour=16, minute=30), "status": "scheduled", "description": "Today scheduled"},
        
        # Upcoming appointments
        {"user": created_users[2], "time": now + timedelta(days=1, hours=2), "status": "scheduled", "description": "Tomorrow"},
        {"user": created_users[3], "time": now + timedelta(days=3), "status": "scheduled", "description": "3 days ahead"},
        {"user": created_users[4], "time": now + timedelta(days=7), "status": "cancelled", "description": "Next week cancelled"},
        
        # Past appointments
        {"user": created_users[0], "time": now - timedelta(days=1), "status": "scheduled", "description": "Yesterday"},
        {"user": created_users[1], "time": now - timedelta(days=2), "status": "scheduled", "description": "2 days ago"},
    ]
    
    created_appointments = []
    
    for i, scenario in enumerate(appointment_scenarios):
        appointment_data = {
            "user_id": scenario["user"]["id"],
            "appointment_time": scenario["time"].isoformat(),
            "status": scenario["status"]
        }
        
        try:
            response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
            if response.status_code == 201:
                appointment = response.json()
                created_appointments.append(appointment)
                print(f"   ✅ Appointment {i+1}: {scenario['description']} for {scenario['user']['name']} (ID: {appointment['id']})")
            else:
                print(f"   ❌ Failed to create appointment: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error creating appointment: {e}")
    
    # 3. Trigger some reminders to create different reminder types
    print("\n3. Triggering some reminders...")
    
    # Trigger reminders for a few appointments to create variety
    for i, appointment in enumerate(created_appointments[:3]):  # First 3 appointments
        try:
            response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Reminder sent for appointment {appointment['id']}: {result['reminder_type']}")
            else:
                print(f"   ⚠️  Reminder failed for appointment {appointment['id']}: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error triggering reminder: {e}")
    
    # 4. Summary
    print(f"\n📊 Test Data Summary:")
    print(f"   👥 Created {len(created_users)} users")
    print(f"   📅 Created {len(created_appointments)} appointments")
    print(f"   🔔 Triggered reminders for 3 appointments")
    
    print(f"\n🧪 Test Scenarios Created:")
    print(f"   📅 Today appointments: 2")
    print(f"   📅 Upcoming appointments: 3") 
    print(f"   📅 Past appointments: 2")
    print(f"   ✅ Scheduled status: 6")
    print(f"   ❌ Cancelled status: 1")
    print(f"   📧 Email preference users: 2")
    print(f"   📱 SMS preference users: 2")
    print(f"   💬 WhatsApp preference users: 1")
    
    print(f"\n🎯 Search & Filter Test Cases:")
    print(f"   🔍 Search 'John' → Should find John Doe")
    print(f"   🔍 Search '9876543210' → Should find John Doe")
    print(f"   🔍 Search appointment ID → Should find specific appointment")
    print(f"   📊 Filter by 'Today' → Should show 2 appointments")
    print(f"   📊 Filter by 'Upcoming' → Should show 3 appointments")
    print(f"   📊 Filter by 'Past' → Should show 2 appointments")
    print(f"   📊 Filter by 'Cancelled' → Should show 1 appointment")
    print(f"   📊 Filter by reminder type → Should show reminded vs pending")
    
    print(f"\n✅ Test data created successfully!")
    print(f"💡 Open Admin Dashboard → Appointments tab to test search & filters")

if __name__ == "__main__":
    create_test_data()