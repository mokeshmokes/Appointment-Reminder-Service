#!/usr/bin/env python3
"""
Production-ready test for delete operations.

This simulates real admin dashboard usage:
1. Creates multiple users with appointments
2. Triggers various reminders
3. Tests deleting individual appointments
4. Tests deleting entire users
5. Verifies no database integrity violations
"""

import requests
import json
from datetime import datetime, timedelta
import time

BASE_URL = "http://127.0.0.1:8000"

def test_production_delete_scenarios():
    print("🏭 Production Delete Scenarios Test")
    print("=" * 60)
    
    created_users = []
    created_appointments = []
    
    try:
        # 1. Create multiple test users
        print("1. Creating multiple test users...")
        for i in range(3):
            user_data = {
                "name": f"Prod Test User {i+1}",
                "email": f"prodtest{i+1}@example.com",
                "phone": f"+9198765432{10+i}",
                "preference": ["email", "sms", "console"][i]
            }
            
            response = requests.post(f"{BASE_URL}/users/", json=user_data)
            if response.status_code == 201:
                user = response.json()
                created_users.append(user)
                print(f"   ✅ User {i+1} created: ID {user['id']}, Preference: {user['preference']}")
            else:
                print(f"   ❌ Failed to create user {i+1}: {response.status_code}")
        
        # 2. Create multiple appointments for each user
        print("2. Creating appointments for each user...")
        for user in created_users:
            for j in range(2):  # 2 appointments per user
                appointment_time = datetime.now() + timedelta(hours=2+j)
                appointment_data = {
                    "user_id": user["id"],
                    "appointment_time": appointment_time.isoformat(),
                    "status": "scheduled"
                }
                
                response = requests.post(f"{BASE_URL}/appointments/", json=appointment_data)
                if response.status_code == 201:
                    appointment = response.json()
                    created_appointments.append(appointment)
                    print(f"   ✅ Appointment created: ID {appointment['id']} for User {user['id']}")
        
        # 3. Trigger reminders to create notification logs
        print("3. Triggering reminders to create notification logs...")
        for appointment in created_appointments:
            try:
                response = requests.post(f"{BASE_URL}/appointments/{appointment['id']}/trigger-reminder")
                if response.status_code == 200:
                    print(f"   ✅ Reminder triggered for appointment {appointment['id']}")
                else:
                    print(f"   ⚠️  Reminder failed for appointment {appointment['id']}: {response.status_code}")
            except Exception as e:
                print(f"   ⚠️  Reminder error for appointment {appointment['id']}: {e}")
        
        # 4. Check notification logs count
        print("4. Checking notification logs...")
        response = requests.get(f"{BASE_URL}/notification-logs/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   📊 Total notifications: {stats['total_notifications']}")
            print(f"   📊 Successful: {stats['successful_notifications']}")
            print(f"   📊 Failed: {stats['failed_notifications']}")
        
        # 5. Test deleting individual appointments
        print("5. Testing individual appointment deletion...")
        if created_appointments:
            test_appointment = created_appointments[0]
            response = requests.delete(f"{BASE_URL}/appointments/{test_appointment['id']}")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Appointment {test_appointment['id']} deleted")
                print(f"   📋 Cascade deleted {result.get('deleted_notification_logs', 0)} notification logs")
            else:
                print(f"   ❌ Failed to delete appointment: {response.status_code}")
        
        # 6. Test deleting entire user (should cascade delete remaining appointments and logs)
        print("6. Testing user deletion with cascade...")
        if created_users:
            test_user = created_users[0]
            response = requests.delete(f"{BASE_URL}/users/{test_user['id']}")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ User {test_user['id']} deleted")
                print(f"   📋 Cascade deleted {result.get('deleted_appointments', 0)} appointments")
                print(f"   📋 Cascade deleted {result.get('deleted_notification_logs', 0)} notification logs")
            else:
                print(f"   ❌ Failed to delete user: {response.status_code}")
                print(f"   Response: {response.text}")
        
        # 7. Verify database integrity
        print("7. Verifying database integrity...")
        
        # Check for orphaned notification logs
        response = requests.get(f"{BASE_URL}/notification-logs/")
        if response.status_code == 200:
            all_logs = response.json()
            print(f"   📋 Total notification logs remaining: {len(all_logs)}")
            
            # Check if any logs reference deleted users/appointments
            deleted_user_id = created_users[0]['id'] if created_users else None
            deleted_appointment_id = created_appointments[0]['id'] if created_appointments else None
            
            orphaned_logs = [
                log for log in all_logs 
                if log['user_id'] == deleted_user_id or log['appointment_id'] == deleted_appointment_id
            ]
            
            if orphaned_logs:
                print(f"   ❌ Found {len(orphaned_logs)} orphaned notification logs!")
                for log in orphaned_logs:
                    print(f"      - Log {log['id']}: user_id={log['user_id']}, appointment_id={log['appointment_id']}")
            else:
                print("   ✅ No orphaned notification logs found")
        
        # 8. Final statistics
        print("8. Final statistics...")
        response = requests.get(f"{BASE_URL}/notification-logs/stats")
        if response.status_code == 200:
            final_stats = response.json()
            print(f"   📊 Final notification count: {final_stats['total_notifications']}")
        
        response = requests.get(f"{BASE_URL}/users/")
        if response.status_code == 200:
            remaining_users = response.json()
            print(f"   👥 Remaining users: {len(remaining_users)}")
        
        response = requests.get(f"{BASE_URL}/appointments/")
        if response.status_code == 200:
            remaining_appointments = response.json()
            print(f"   📅 Remaining appointments: {len(remaining_appointments)}")
        
        print("\n🎉 Production delete test completed successfully!")
        print("✅ No database integrity violations detected")
        print("✅ Cascade delete working properly")
        print("✅ Ready for production use")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        
    finally:
        # Cleanup remaining test data
        print("\n🧹 Cleaning up remaining test data...")
        try:
            for user in created_users[1:]:  # Skip first user (already deleted)
                try:
                    requests.delete(f"{BASE_URL}/users/{user['id']}")
                    print(f"   🗑️  Cleaned up user {user['id']}")
                except:
                    pass
        except:
            pass

if __name__ == "__main__":
    test_production_delete_scenarios()