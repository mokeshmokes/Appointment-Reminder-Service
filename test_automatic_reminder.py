#!/usr/bin/env python3
"""
Test script to verify automatic reminder logging works.

This creates an appointment that should trigger automatically
and checks if the notification is logged.
"""

import requests
import json
from datetime import datetime, timedelta
import time

BASE_URL = "http://127.0.0.1:8000"

def test_automatic_reminder():
    print("🧪 Testing Automatic Reminder Logging")
    print("=" * 50)
    
    # 1. Create a test user with console preference (for testing)
    print("1. Creating test user with console preference...")
    user_data = {
        "name": "Auto Test User",
        "email": "autotest@example.com", 
        "phone": "+919876543211",
        "preference": "console"  # Console for easy testing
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
    
    # 2. Create an appointment that should trigger soon (61 minutes from now)
    # The scheduler checks every minute and sends reminders 60 minutes before
    print("2. Creating appointment for automatic reminder...")
    appointment_time = datetime.now() + timedelta(minutes=61)  # 61 minutes from now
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
            print(f"   📅 Scheduled for: {appointment_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   ⏰ Reminder should trigger in ~1 minute")
        else:
            print(f"   ❌ Failed to create appointment: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error creating appointment: {e}")
        return
    
    # 3. Wait and check for automatic reminder
    print("3. Waiting for automatic reminder (checking every 10 seconds)...")
    
    for i in range(12):  # Check for 2 minutes
        time.sleep(10)
        print(f"   ⏳ Checking... ({i+1}/12)")
        
        try:
            # Check if appointment was reminded
            response = requests.get(f"{BASE_URL}/appointments/{appointment['id']}")
            if response.status_code == 200:
                appt = response.json()
                if appt['reminded']:
                    print(f"   ✅ Appointment was reminded! Type: {appt['reminder_type']}")
                    break
        except Exception as e:
            print(f"   ❌ Error checking appointment: {e}")
    
    # 4. Check notification logs for the automatic reminder
    print("4. Checking notification logs for automatic reminder...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/", params={
            "user_id": user["id"]
        })
        if response.status_code == 200:
            logs = response.json()
            print(f"   ✅ Found {len(logs)} notification logs for this user")
            
            for log in logs:
                print(f"   📋 Log ID {log['id']}:")
                print(f"      - Type: {log['notification_type']}")
                print(f"      - Status: {log['status']}")
                print(f"      - Message: {log['message']}")
                print(f"      - Sent at: {log['sent_at']}")
        else:
            print(f"   ❌ Failed to get logs: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting logs: {e}")
    
    print("\n🎉 Automatic reminder test completed!")

if __name__ == "__main__":
    test_automatic_reminder()