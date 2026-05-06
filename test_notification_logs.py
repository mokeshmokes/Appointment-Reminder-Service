#!/usr/bin/env python3
"""
Test script for notification logs functionality.

This script:
1. Creates a test user and appointment
2. Triggers a reminder manually
3. Checks if the notification log was created
4. Verifies the API endpoints work
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_notification_logs():
    print("🧪 Testing Notification Logs System")
    print("=" * 50)
    
    # 1. Create a test user
    print("1. Creating test user...")
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "phone": "+919876543210",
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
    
    # 2. Create a test appointment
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
    
    # 3. Trigger a manual reminder
    print("3. Triggering manual reminder...")
    try:
        response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Reminder triggered: {result['message']}")
        else:
            print(f"   ❌ Failed to trigger reminder: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error triggering reminder: {e}")
    
    # 4. Check notification logs
    print("4. Checking notification logs...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/")
        if response.status_code == 200:
            logs = response.json()
            print(f"   ✅ Retrieved {len(logs)} notification logs")
            
            if logs:
                latest_log = logs[0]  # Most recent first
                print(f"   📋 Latest log:")
                print(f"      - ID: {latest_log['id']}")
                print(f"      - User: {latest_log['user_name']}")
                print(f"      - Type: {latest_log['notification_type']}")
                print(f"      - Status: {latest_log['status']}")
                print(f"      - Message: {latest_log['message']}")
                print(f"      - Sent at: {latest_log['sent_at']}")
        else:
            print(f"   ❌ Failed to get logs: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting logs: {e}")
    
    # 5. Check notification stats
    print("5. Checking notification stats...")
    try:
        response = requests.get(f"{BASE_URL}/notification-logs/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ Notification stats:")
            print(f"      - Total notifications: {stats['total_notifications']}")
            print(f"      - Successful: {stats['successful_notifications']}")
            print(f"      - Failed: {stats['failed_notifications']}")
            print(f"      - Email: {stats['email_notifications']}")
            print(f"      - SMS: {stats['sms_notifications']}")
            print(f"      - WhatsApp: {stats['whatsapp_notifications']}")
        else:
            print(f"   ❌ Failed to get stats: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting stats: {e}")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    test_notification_logs()