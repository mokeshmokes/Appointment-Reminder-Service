"""
Test script for trigger reminder functionality.
Run this to test the manual reminder trigger endpoint.
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_trigger_reminder():
    """Test trigger reminder endpoint"""
    
    print("🔔 Testing Trigger Reminder Endpoint...")
    print("=" * 50)
    
    # First, get list of appointments to find a valid ID
    try:
        print("\n📋 Getting appointments list...")
        response = requests.get(f"{BASE_URL}/appointments/")
        
        if response.status_code == 200:
            appointments = response.json()
            print(f"Found {len(appointments)} appointments")
            
            if appointments:
                # Use the first appointment for testing
                test_appt = appointments[0]
                appt_id = test_appt["id"]
                print(f"Testing with appointment ID: {appt_id}")
                print(f"User ID: {test_appt.get('user_id')}")
                print(f"Current reminded status: {test_appt.get('reminded')}")
                
                # Test trigger reminder
                print(f"\n🚀 Triggering reminder for appointment {appt_id}...")
                trigger_response = requests.post(f"{BASE_URL}/appointments/{appt_id}/trigger-reminder")
                
                if trigger_response.status_code == 200:
                    result = trigger_response.json()
                    print("✅ Reminder triggered successfully!")
                    print(f"   Success: {result.get('success')}")
                    print(f"   Message: {result.get('message')}")
                    print(f"   User: {result.get('user_name')}")
                    print(f"   Reminder Type: {result.get('reminder_type')}")
                    print(f"   Sent At: {result.get('sent_at')}")
                else:
                    print(f"❌ Trigger failed: {trigger_response.status_code}")
                    print(f"   Error: {trigger_response.text}")
                    
            else:
                print("No appointments found. Create an appointment first.")
                
        else:
            print(f"❌ Failed to get appointments: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Test error: {e}")

def test_invalid_cases():
    """Test error handling for invalid cases"""
    
    print("\n\n🧪 Testing Error Handling...")
    print("=" * 50)
    
    # Test invalid appointment ID
    try:
        print("\n1. Testing invalid appointment ID...")
        response = requests.post(f"{BASE_URL}/appointments/99999/trigger-reminder")
        
        if response.status_code == 404:
            print("✅ Correctly returned 404 for invalid appointment ID")
            error_detail = response.json().get("detail", "")
            print(f"   Error message: {error_detail}")
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing invalid ID: {e}")

if __name__ == "__main__":
    print("🧪 Trigger Reminder Test Suite")
    print("=" * 60)
    print("Make sure the FastAPI server is running:")
    print("uvicorn main:app --reload")
    print("=" * 60)
    
    test_trigger_reminder()
    test_invalid_cases()
    
    print("\n✅ Test completed!")
    print("\nTo test in browser:")
    print("1. Go to Admin Dashboard (/admin)")
    print("2. Look for 'Send Reminder' button in appointments table")
    print("3. Click the green send icon next to any appointment")
    print("4. Check that reminder is sent and status updates")