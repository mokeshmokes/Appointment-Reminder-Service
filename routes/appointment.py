from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timezone

from database import get_db
from logger import get_logger
import models
import schemas

router = APIRouter(prefix="/appointments", tags=["Appointments"])
logger = get_logger(__name__)


def _to_naive_utc(dt) -> "datetime":
    """
    Convert a datetime to a naive UTC datetime for consistent DB storage.
    - If the datetime is timezone-aware (e.g. sent as ISO 8601 with Z / +00:00
      from the frontend), convert to UTC then strip the tzinfo.
    - If already naive, assume it is already UTC and return as-is.
    """
    from datetime import datetime
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=list[schemas.AppointmentResponse],
    summary="List all appointments",
)
def get_appointments(db: Session = Depends(get_db)):
    """Return all appointments that have a valid user_id."""
    try:
        # Count orphaned rows first so we can warn about them
        null_count = (
            db.query(models.Appointment)
            .filter(models.Appointment.user_id == None)  # noqa: E711
            .count()
        )
        if null_count:
            logger.warning(
                "%s appointment(s) have NULL user_id and are excluded from results. "
                "Run: DELETE FROM appointments WHERE user_id IS NULL;",
                null_count,
            )

        # Only return rows with a valid user_id — prevents ResponseValidationError
        appts = (
            db.query(models.Appointment)
            .filter(models.Appointment.user_id != None)  # noqa: E711
            .all()
        )
        logger.debug("Fetched %s appointments (%s orphaned excluded).", len(appts), null_count)
        return appts
    except Exception as exc:
        logger.error("Failed to fetch appointments: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.post(
    "/",
    response_model=schemas.AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an appointment",
)
def create_appointment(data: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    """Create an appointment. The referenced `user_id` must exist."""
    try:
        user = db.query(models.User).filter(models.User.id == data.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {data.user_id} not found. Create the user first.",
            )

        appt = models.Appointment(
            user_id=data.user_id,
            appointment_time=_to_naive_utc(data.appointment_time),
            status=data.status,
        )
        db.add(appt)
        db.commit()
        db.refresh(appt)
        logger.info(
            "Appointment created — id=%s user_id=%s time=%s",
            appt.id, appt.user_id, appt.appointment_time,
        )
        return appt

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to create appointment: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.delete(
    "/admin/cleanup-orphans",
    status_code=status.HTTP_200_OK,
    summary="Delete appointments with NULL user_id (admin cleanup)",
    tags=["Admin"],
)
def cleanup_orphaned_appointments(db: Session = Depends(get_db)):
    """
    Permanently delete all appointments where user_id IS NULL.
    These rows were created before the foreign-key constraint was enforced
    and cause ResponseValidationError on GET /appointments/.

    Equivalent SQL:  DELETE FROM appointments WHERE user_id IS NULL;

    NOTE: This route is intentionally placed BEFORE /{appointment_id} routes
    so FastAPI matches the literal path "/admin/cleanup-orphans" first,
    not the integer path parameter.
    """
    try:
        orphans = (
            db.query(models.Appointment)
            .filter(models.Appointment.user_id == None)  # noqa: E711
            .all()
        )
        count = len(orphans)
        for row in orphans:
            db.delete(row)
        db.commit()
        logger.info("Cleanup: deleted %s orphaned appointment(s) with NULL user_id.", count)
        return {
            "deleted": count,
            "message": f"Deleted {count} orphaned appointment(s) with NULL user_id.",
        }
    except Exception as exc:
        db.rollback()
        logger.error("Cleanup failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cleanup error: {exc}",
        )


@router.get(
    "/{appointment_id}",
    response_model=schemas.AppointmentResponse,
    summary="Get an appointment by ID",
)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Return a single appointment by ID."""
    try:
        appt = db.query(models.Appointment).filter(
            models.Appointment.id == appointment_id
        ).first()
        if not appt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Appointment {appointment_id} not found.",
            )
        return appt
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to fetch appointment id=%s: %s", appointment_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.put(
    "/{appointment_id}",
    response_model=schemas.AppointmentResponse,
    summary="Edit an appointment (resets reminder)",
)
def update_appointment(
    appointment_id: int,
    data: schemas.AppointmentUpdate,
    db: Session = Depends(get_db),
):
    """
    Full update of an appointment's time and status.
    Always resets reminded=False and reminder_sent_time=None so the
    scheduler will send a fresh reminder for the new time.
    """
    try:
        appt = db.query(models.Appointment).filter(
            models.Appointment.id == appointment_id
        ).first()
        if not appt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Appointment {appointment_id} not found.",
            )

        appt.appointment_time   = _to_naive_utc(data.appointment_time)
        appt.status             = data.status
        appt.reminded           = False
        appt.reminder_sent_time = None
        appt.reminder_type      = None

        db.commit()
        db.refresh(appt)
        logger.info(
            "Appointment id=%s updated → time=%s status=%s (reminder reset)",
            appointment_id, appt.appointment_time, appt.status,
        )
        return appt

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to update appointment id=%s: %s", appointment_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.delete(
    "/{appointment_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete an appointment",
)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Delete an appointment and all its notification logs."""
    try:
        appt = db.query(models.Appointment).filter(
            models.Appointment.id == appointment_id
        ).first()
        if not appt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Appointment {appointment_id} not found.",
            )

        # Count related notification logs for logging
        notification_count = db.query(models.NotificationLog).filter(
            models.NotificationLog.appointment_id == appointment_id
        ).count()

        # Delete appointment (cascade will handle notification logs)
        db.delete(appt)
        db.commit()
        
        logger.info(
            "Appointment id=%s deleted successfully. Cascade deleted: %d notification logs.",
            appointment_id, notification_count
        )
        
        return {
            "message": f"Appointment {appointment_id} deleted successfully.",
            "deleted_notification_logs": notification_count
        }

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to delete appointment id=%s: %s", appointment_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )

@router.post(
    "/{appointment_id}/trigger-reminder",
    summary="Manually trigger appointment reminder",
    description="Send immediate reminder for an appointment (admin only)"
)
def trigger_appointment_reminder(appointment_id: int, db: Session = Depends(get_db)):
    """
    Manually trigger an appointment reminder.
    
    This endpoint allows admins to send immediate reminders for appointments.
    The reminder will be sent based on the user's preference (email/sms/whatsapp).
    
    Updates reminder tracking fields after successful send.
    """
    try:
        # Find appointment
        appt = db.query(models.Appointment).filter(
            models.Appointment.id == appointment_id
        ).first()
        if not appt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Appointment {appointment_id} not found."
            )
        
        # Find related user
        user = db.query(models.User).filter(models.User.id == appt.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {appt.user_id} not found for appointment {appointment_id}."
            )
        
        # Import notification services
        from services.email_service import send_reminder_email
        from services.sms_service import send_reminder_sms
        from services.whatsapp_service import send_whatsapp_reminder
        from services.notification_logger import (
            log_email_notification,
            log_sms_notification,
            log_whatsapp_notification
        )
        from datetime import datetime
        
        preference = (user.preference or "email").strip().lower()
        success = False
        reminder_type = "failed"
        
        logger.info(
            "Manual reminder trigger for appointment id=%s, user=%s, preference=%s",
            appointment_id, user.name, preference
        )
        
        # Send reminder based on user preference
        if preference == "email":
            if not user.email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"User {user.name} has no email address configured."
                )
            success = send_reminder_email(
                to_email=user.email,
                user_name=user.name,
                appointment_time=appt.appointment_time
            )
            reminder_type = "email" if success else "failed"
            
            # Log the notification attempt
            message = "Manual email reminder sent successfully" if success else "Manual email delivery failed"
            log_email_notification(db, appt.id, user.id, success, message)
            
        elif preference == "sms":
            if not user.phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"User {user.name} has no phone number configured."
                )
            success = send_reminder_sms(
                to_number=user.phone,
                user_name=user.name,
                appointment_time=appt.appointment_time
            )
            reminder_type = "sms" if success else "failed"
            
            # Log the notification attempt
            message = "Manual SMS reminder sent successfully" if success else "Manual SMS delivery failed"
            log_sms_notification(db, appt.id, user.id, success, message)
            
        elif preference == "whatsapp":
            if not user.phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"User {user.name} has no phone number configured."
                )
            success = send_whatsapp_reminder(
                to_number=user.phone,
                user_name=user.name,
                appointment_time=appt.appointment_time
            )
            reminder_type = "whatsapp" if success else "failed"
            
            # Log the notification attempt
            message = "Manual WhatsApp reminder sent successfully" if success else "Manual WhatsApp delivery failed"
            log_whatsapp_notification(db, appt.id, user.id, success, message)
            
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid preference '{preference}'. Must be email, sms, or whatsapp."
            )
        
        if not success:
            # Create more specific error message based on preference
            if preference == "email":
                error_detail = f"Failed to send email reminder to {user.email}"
            elif preference == "sms":
                error_detail = f"Failed to send SMS reminder to {user.phone}"
            elif preference == "whatsapp":
                error_detail = f"Failed to send WhatsApp reminder to {user.phone}"
            else:
                error_detail = f"Failed to send {preference} reminder"
                
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=error_detail
            )
        
        # Update reminder tracking fields
        appt.reminded = True
        appt.reminder_sent_time = datetime.utcnow()
        appt.reminder_type = reminder_type
        
        db.commit()
        db.refresh(appt)
        
        logger.info(
            "✅ Manual reminder sent successfully for appointment id=%s via %s",
            appointment_id, reminder_type
        )
        
        return {
            "success": True,
            "message": f"Reminder sent successfully via {reminder_type}",
            "appointment_id": appointment_id,
            "user_name": user.name,
            "reminder_type": reminder_type,
            "sent_at": appt.reminder_sent_time.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to trigger reminder for appointment id=%s: %s", appointment_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Reminder trigger error: {exc}"
        )