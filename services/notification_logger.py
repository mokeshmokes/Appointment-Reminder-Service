"""
Notification logging service.

Tracks all notification deliveries for monitoring and analytics.
"""

from datetime import datetime
from sqlalchemy.orm import Session
from typing import Optional

import models
from logger import get_logger

logger = get_logger(__name__)


def log_notification(
    db: Session,
    appointment_id: int,
    user_id: int,
    notification_type: str,
    status: str,
    message: Optional[str] = None
) -> bool:
    """
    Log a notification delivery attempt.
    
    Args:
        db: Database session
        appointment_id: ID of the appointment
        user_id: ID of the user
        notification_type: Type of notification ("email", "sms", "whatsapp", "console")
        status: Delivery status ("success", "failed")
        message: Optional success message or error details
        
    Returns:
        bool: True if logged successfully, False otherwise
    """
    try:
        log_entry = models.NotificationLog(
            appointment_id=appointment_id,
            user_id=user_id,
            notification_type=notification_type,
            status=status,
            message=message or "",
            sent_at=datetime.utcnow()
        )
        
        db.add(log_entry)
        db.commit()
        
        logger.info(
            "Notification logged: appointment_id=%s, user_id=%s, type=%s, status=%s",
            appointment_id, user_id, notification_type, status
        )
        
        return True
        
    except Exception as exc:
        logger.error(
            "Failed to log notification: appointment_id=%s, user_id=%s, error=%s",
            appointment_id, user_id, exc
        )
        db.rollback()
        return False


def log_email_notification(
    db: Session,
    appointment_id: int,
    user_id: int,
    success: bool,
    message: Optional[str] = None
) -> bool:
    """Log an email notification delivery."""
    status = "success" if success else "failed"
    return log_notification(
        db, appointment_id, user_id, "email", status, message
    )


def log_sms_notification(
    db: Session,
    appointment_id: int,
    user_id: int,
    success: bool,
    message: Optional[str] = None
) -> bool:
    """Log an SMS notification delivery."""
    status = "success" if success else "failed"
    return log_notification(
        db, appointment_id, user_id, "sms", status, message
    )


def log_whatsapp_notification(
    db: Session,
    appointment_id: int,
    user_id: int,
    success: bool,
    message: Optional[str] = None
) -> bool:
    """Log a WhatsApp notification delivery."""
    status = "success" if success else "failed"
    return log_notification(
        db, appointment_id, user_id, "whatsapp", status, message
    )


def log_console_notification(
    db: Session,
    appointment_id: int,
    user_id: int,
    message: Optional[str] = None
) -> bool:
    """Log a console notification (always successful)."""
    return log_notification(
        db, appointment_id, user_id, "console", "success", message
    )