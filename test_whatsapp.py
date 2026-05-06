"""
Quick test script to verify WhatsApp integration works.
Run this AFTER filling in your Twilio credentials in .env

Usage:
    python test_whatsapp.py
"""

import sys
sys.path.insert(0, '.')

from datetime import datetime, timedelta
from services.whatsapp_service import send_whatsapp_reminder
from config import settings

print("=" * 70)
print("WhatsApp Integration Test")
print("=" * 70)

# Check credentials
print(f"\n1. Checking Twilio credentials...")
print(f"   TWILIO_SID  : {'✅ SET' if settings.twilio_sid else '❌ NOT SET'}")
print(f"   TWILIO_AUTH : {'✅ SET' if settings.twilio_auth else '❌ NOT SET'}")

if not settings.twilio_sid or not settings.twilio_auth:
    print("\n❌ ERROR: Twilio credentials not configured!")
    print("\nTo fix:")
    print("1. Open .env file")
    print("2. Replace 'your_twilio_account_sid_here' with your actual SID")
    print("3. Replace 'your_twilio_auth_token_here' with your actual token")
    print("\nGet credentials from: https://console.twilio.com")
    sys.exit(1)

# Test sending
print(f"\n2. Testing WhatsApp send to +919786379774...")
test_time = datetime.utcnow() + timedelta(hours=1)

success = send_whatsapp_reminder(
    to_number="+919786379774",
    user_name="Test User",
    appointment_time=test_time,
)

print("\n" + "=" * 70)
if success:
    print("✅ SUCCESS! WhatsApp message sent.")
    print("\nCheck WhatsApp on +919786379774 for the message.")
else:
    print("❌ FAILED! Check the error messages above.")
    print("\nCommon issues:")
    print("• Sandbox not joined — send 'join <word>' to +14155238886")
    print("• Wrong credentials in .env")
    print("• Twilio SDK not installed — run: pip install twilio")
print("=" * 70)
