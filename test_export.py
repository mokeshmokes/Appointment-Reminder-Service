"""
Simple test script to verify export functionality works.
Run this to test the CSV export endpoints.
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_export_endpoints():
    """Test both export endpoints"""
    
    print("🧪 Testing Export Endpoints...")
    
    # Test users export
    try:
        print("\n📊 Testing /export/users...")
        response = requests.get(f"{BASE_URL}/export/users")
        
        if response.status_code == 200:
            print("✅ Users export successful!")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Disposition: {response.headers.get('content-disposition')}")
            print(f"   Response size: {len(response.content)} bytes")
            
            # Show first few lines of CSV
            csv_content = response.content.decode('utf-8')
            lines = csv_content.split('\n')[:3]
            print("   CSV Preview:")
            for line in lines:
                print(f"     {line}")
        else:
            print(f"❌ Users export failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Users export error: {e}")
    
    # Test appointments export
    try:
        print("\n📅 Testing /export/appointments...")
        response = requests.get(f"{BASE_URL}/export/appointments")
        
        if response.status_code == 200:
            print("✅ Appointments export successful!")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Disposition: {response.headers.get('content-disposition')}")
            print(f"   Response size: {len(response.content)} bytes")
            
            # Show first few lines of CSV
            csv_content = response.content.decode('utf-8')
            lines = csv_content.split('\n')[:3]
            print("   CSV Preview:")
            for line in lines:
                print(f"     {line}")
        else:
            print(f"❌ Appointments export failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Appointments export error: {e}")

if __name__ == "__main__":
    print("🚀 Export Feature Test")
    print("=" * 50)
    print("Make sure the FastAPI server is running:")
    print("uvicorn main:app --reload")
    print("=" * 50)
    
    test_export_endpoints()
    
    print("\n✅ Test completed!")
    print("\nTo test in browser:")
    print(f"- Users: {BASE_URL}/export/users")
    print(f"- Appointments: {BASE_URL}/export/appointments")