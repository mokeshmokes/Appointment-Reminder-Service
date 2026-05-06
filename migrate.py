"""
One-time database migration script.

Migrates the `users` table from the old single `contact` column
to the new split `email` + `phone` columns.

Safe to run multiple times — each step checks before acting.

Usage:
    python migrate.py
"""

import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from database import engine

def run():
    with engine.connect() as conn:

        # ── Check which columns currently exist ───────────────────────────────
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'users'
        """))
        existing = {row[0] for row in result}
        print("Current users columns:", sorted(existing))

        # ── Add email column if missing ───────────────────────────────────────
        if 'email' not in existing:
            conn.execute(text("ALTER TABLE users ADD COLUMN email VARCHAR"))
            conn.commit()
            print("✅ Added column: email")
        else:
            print("OK  email column already exists")

        # ── Add phone column if missing ───────────────────────────────────────
        if 'phone' not in existing:
            conn.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR"))
            conn.commit()
            print("✅ Added column: phone")
        else:
            print("OK  phone column already exists")

        # ── Migrate data from contact → email/phone ───────────────────────────
        # If contact column exists, copy its value to email (best-effort)
        if 'contact' in existing:
            # Copy contact value to email for users whose preference is email
            conn.execute(text("""
                UPDATE users
                SET email = contact
                WHERE preference = 'email'
                  AND (email IS NULL OR email = '')
                  AND contact IS NOT NULL
            """))
            # Copy contact value to phone for users whose preference is sms/whatsapp
            conn.execute(text("""
                UPDATE users
                SET phone = contact
                WHERE preference IN ('sms', 'whatsapp')
                  AND (phone IS NULL OR phone = '')
                  AND contact IS NOT NULL
            """))
            conn.commit()
            print("✅ Migrated contact → email/phone based on preference")

            # Drop the old contact column
            conn.execute(text("ALTER TABLE users DROP COLUMN IF EXISTS contact"))
            conn.commit()
            print("✅ Dropped old contact column")
        else:
            print("OK  contact column already removed")

        # ── Add reminder_sent_time to appointments if missing ─────────────────
        result2 = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'appointments'
        """))
        appt_cols = {row[0] for row in result2}
        print("Current appointments columns:", sorted(appt_cols))

        for col, coltype in [
            ('reminder_sent_time', 'TIMESTAMP'),
            ('reminder_type',      'VARCHAR'),
        ]:
            if col not in appt_cols:
                conn.execute(text(f"ALTER TABLE appointments ADD COLUMN {col} {coltype}"))
                conn.commit()
                print(f"✅ Added column: appointments.{col}")
            else:
                print(f"OK  appointments.{col} already exists")

        print()
        print("Migration complete.")

if __name__ == "__main__":
    run()
