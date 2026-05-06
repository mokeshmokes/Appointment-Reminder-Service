"""
Background scheduler — checks appointments on a fixed interval and sends
reminders REMINDER_LEAD_MINUTES before each appointment.

Reminder dispatch order (based on user.preference):
    "email"   → SMTP email via services/email_service.py
    "sms"     → Twilio SMS via services/sms_service.py
    "console" → log-only (useful for testing without credentials)
    anything else → falls back to console

Tracking fields updated after every reminder attempt:
    reminded           = True
    reminder_sent_time = UTC timestamp
    reminder_type      = "email" | "sms" | "console" | "failed"
"""

from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED

from config import settings
from database import SessionLocal
from logger import get_logger
import models
from services.email_service import send_reminder_email
from services.sms_service import send_reminder_sms
from services.whatsapp_service import send_whatsapp_reminder
from services.notification_logger import (
    log_email_notification,
    log_sms_notification,
    log_whatsapp_notification,
    log_console_notification
)

logger = get_logger(__name__)


# ── Core job ──────────────────────────────────────────────────────────────────

def check_appointments() -> None:
    """
    Scheduled job: query all un-reminded, scheduled appointments and
    dispatch reminders for those within the lead-time window.
    """
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)  # naive UTC
    logger.debug("⏱  Scheduler tick at %s UTC", now_utc.strftime("%H:%M:%S"))

    db = SessionLocal()
    try:
        pending = (
            db.query(models.Appointment)
            .filter(
                models.Appointment.status == "scheduled",
                models.Appointment.reminded == False,  # noqa: E712
            )
            .all()
        )

        if not pending:
            logger.debug("No pending appointments to remind.")
            return

        lead = timedelta(minutes=settings.REMINDER_LEAD_MINUTES)

        for appt in pending:
            # appointment_time is stored as naive UTC in the DB
            appt_time = appt.appointment_time
            reminder_window_start = appt_time - lead

            # Skip if it's not yet time to remind
            if reminder_window_start > now_utc:
                continue

            # Skip if the appointment is already in the past (missed window)
            if appt_time < now_utc:
                logger.warning(
                    "Appointment ID %s at %s is in the past and was never reminded. "
                    "Marking as reminded (type=missed).",
                    appt.id, appt_time,
                )
                _mark_reminded(db, appt, reminder_type="missed")
                continue

            logger.info(
                "🔔 Reminder due — Appointment ID %s | user_id=%s | time=%s",
                appt.id, appt.user_id, appt_time,
            )

            _dispatch_reminder(db, appt)

    except Exception as exc:
        logger.error("❌ Unhandled error in check_appointments: %s", exc, exc_info=True)
        db.rollback()
    finally:
        db.close()


# ── Dispatch helpers ──────────────────────────────────────────────────────────

def _dispatch_reminder(db, appt: models.Appointment) -> None:
    """Fetch the user and send the appropriate reminder based on preference."""
    user = db.query(models.User).filter(models.User.id == appt.user_id).first()

    if not user:
        logger.warning(
            "User id=%s not found for appointment id=%s. "
            "Marking reminded without notification.",
            appt.user_id, appt.id,
        )
        _mark_reminded(db, appt, reminder_type="failed")
        return

    preference = (user.preference or "email").strip().lower()
    success = False
    reminder_type = "failed"

    # ── Debug logs (visible in terminal) ─────────────────────────────────────
    print(f"[Reminder] Appointment ID : {appt.id}")
    print(f"[Reminder] User           : {user.name} (id={user.id})")
    print(f"[Reminder] Preference     : {preference}")

    # ── Route based on preference ────────────────────────────────────────────
    if preference == "email":
        if not user.email:
            logger.error("User id=%s has no email set. Skipping email reminder.", user.id)
            _mark_reminded(db, appt, reminder_type="failed")
            # Log failed attempt
            log_email_notification(db, appt.id, user.id, False, "No email address configured")
            return
        
        print(f"[Reminder] Sending to     : {user.email}")
        success = send_reminder_email(
            to_email=user.email,
            user_name=user.name,
            appointment_time=appt.appointment_time,
        )
        reminder_type = "email" if success else "failed"
        
        # Log the notification attempt
        message = "Email reminder sent successfully" if success else "Email delivery failed"
        log_email_notification(db, appt.id, user.id, success, message)

    elif preference == "sms":
        if not user.phone:
            logger.error("User id=%s has no phone set. Skipping SMS reminder.", user.id)
            _mark_reminded(db, appt, reminder_type="failed")
            # Log failed attempt
            log_sms_notification(db, appt.id, user.id, False, "No phone number configured")
            return
        
        print(f"[Reminder] Sending to     : {user.phone}")
        success = send_reminder_sms(
            to_number=user.phone,
            user_name=user.name,
            appointment_time=appt.appointment_time,
        )
        reminder_type = "sms" if success else "failed"
        
        # Log the notification attempt
        message = "SMS reminder sent successfully" if success else "SMS delivery failed"
        log_sms_notification(db, appt.id, user.id, success, message)

    elif preference == "whatsapp":
        if not user.phone:
            logger.error("User id=%s has no phone set. Skipping WhatsApp reminder.", user.id)
            _mark_reminded(db, appt, reminder_type="failed")
            # Log failed attempt
            log_whatsapp_notification(db, appt.id, user.id, False, "No phone number configured")
            return
        
        print(f"[Reminder] Sending to     : {user.phone}")
        success = send_whatsapp_reminder(
            to_number=user.phone,
            user_name=user.name,
            appointment_time=appt.appointment_time,
        )
        reminder_type = "whatsapp" if success else "failed"
        
        # Log the notification attempt
        message = "WhatsApp reminder sent successfully" if success else "WhatsApp delivery failed"
        log_whatsapp_notification(db, appt.id, user.id, success, message)

    elif preference == "console":
        print(f"[Reminder] Console mode   : logging only")
        _console_reminder(user.name, appt.appointment_time)
        reminder_type = "console"
        success = True
        
        # Log console notification
        log_console_notification(db, appt.id, user.id, "Console reminder logged")

    else:
        logger.warning(
            "Unknown preference '%s' for user id=%s. Falling back to console.",
            preference, user.id,
        )
        print(f"[Reminder] Unknown pref   : falling back to console")
        _console_reminder(user.name, appt.appointment_time)
        reminder_type = "console"
        success = True
        
        # Log console fallback
        log_console_notification(db, appt.id, user.id, f"Fallback to console (unknown preference: {preference})")

    if not success:
        logger.error(
            "❌ Reminder FAILED for appointment id=%s (user=%s, preference=%s).",
            appt.id, user.name, preference,
        )

    _mark_reminded(db, appt, reminder_type=reminder_type)


def _mark_reminded(db, appt: models.Appointment, reminder_type: str) -> None:
    """Persist reminder tracking fields to the database."""
    try:
        appt.reminded = True
        appt.reminder_sent_time = datetime.utcnow()
        appt.reminder_type = reminder_type
        db.commit()
        logger.info(
            "✅ Appointment ID %s marked reminded (type=%s).", appt.id, reminder_type
        )
    except Exception as exc:
        logger.error(
            "❌ Failed to update reminder fields for appointment id=%s: %s",
            appt.id, exc,
        )
        db.rollback()


def _console_reminder(user_name: str, appointment_time: datetime) -> None:
    """Fallback: log the reminder to console/log file."""
    formatted = appointment_time.strftime("%A, %B %d %Y at %I:%M %p UTC")
    logger.info(
        "📋 [CONSOLE REMINDER] Hi %s — your appointment is on %s.",
        user_name, formatted,
    )


# ── Scheduler event listeners ─────────────────────────────────────────────────

def _on_job_error(event) -> None:
    logger.error("❌ Scheduler job crashed: %s", event.exception)


def _on_job_executed(event) -> None:
    logger.debug("Scheduler job '%s' completed successfully.", event.job_id)


# ── Scheduler setup ───────────────────────────────────────────────────────────
# Scheduler is created here but NOT started automatically.
# Call start_scheduler() explicitly from main.py's lifespan so it only
# starts once — after FastAPI is fully initialised — and never blocks
# the Swagger UI or any other startup work.

scheduler = BackgroundScheduler(timezone="UTC")
scheduler.add_job(
    check_appointments,
    trigger="interval",
    minutes=1,                # check every 1 minute (was: seconds=10)
    id="check_appointments",
    name="Appointment Reminder Check",
    max_instances=1,          # prevent overlapping runs if a job takes > 1 min
    misfire_grace_time=60,    # allow up to 60s late start before skipping
)
scheduler.add_listener(_on_job_error, EVENT_JOB_ERROR)
scheduler.add_listener(_on_job_executed, EVENT_JOB_EXECUTED)


def start_scheduler() -> None:
    """
    Start the background scheduler.
    Safe to call multiple times — skips silently if already running.
    Call this from FastAPI's lifespan startup, not at module level.
    """
    if not scheduler.running:
        scheduler.start()
        logger.info(
            "Scheduler started — interval: 1 min, "
            "lead time: %s min before appointment.",
            settings.REMINDER_LEAD_MINUTES,
        )
    else:
        logger.warning("start_scheduler() called but scheduler is already running.")
