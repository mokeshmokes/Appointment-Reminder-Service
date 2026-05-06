"""
Quick smoke test for SMS and WhatsApp notifications.
Run AFTER filling in real Twilio credentials in .env:

    python test_notifications.py

This sends a real message to +919786379774.
"""

import sys
sys.path.insert(0, '.')

from datetime import datetime, timedelta
from config import settings

print("=" * 60)
print("Notification Smoke Test")
print("=" * 60)

# ── Credential check ──────────────────────────────────────────
sid  = settings.twilio_sid
auth = settings.twilio_auth

print(f"\nTWILIO_ACCOUNT_SID : {'✅ SET (' + sid[:8] + '...)' if sid else '❌ NOT SET'}")
print(f"TWILIO_AUTH_TOKEN  : {'✅ SET'                        if auth else '❌ NOT SET'}")
print(f"TWILIO_FROM_NUMBER : {settings.TWILIO_FROM_NUMBER or '❌ NOT SET'}")
print(f"TWILIO_WHATSAPP_FROM: {settings.TWILIO_WHATSAPP_FROM}")

if not sid or not auth:
    print("\n❌ Credentials missing — fill in .env and retry.")
    sys.exit(1)

test_phone   = "+919786379774"
test_time    = datetime.utcnow() + timedelta(hours=1)
test_name    = "Mokesh"

# ── WhatsApp test ─────────────────────────────────────────────
print(f"\n{'─'*60}")
print(f"Testing WhatsApp → {test_phone}")
from services.whatsapp_service import send_whatsapp_reminder
wa_ok = send_whatsapp_reminder(test_phone, test_name, test_time)
print("WhatsApp result:", "✅ SENT" if wa_ok else "❌ FAILED")

# ── SMS test ──────────────────────────────────────────────────
print(f"\n{'─'*60}")
print(f"Testing SMS → {test_phone}")
from services.sms_service import send_reminder_sms
sms_ok = send_reminder_sms(test_phone, test_name, test_time)
print("SMS result:", "✅ SENT" if sms_ok else "❌ FAILED")

print(f"\n{'='*60}")
print("Done.")
