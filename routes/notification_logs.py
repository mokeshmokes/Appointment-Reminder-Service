"""
Notification logs routes.

Provides endpoints to view notification delivery history and statistics.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from database import get_db
from logger import get_logger
import models

router = APIRouter(prefix="/notification-logs", tags=["Notification Logs"])
logger = get_logger(__name__)


class NotificationLogResponse(BaseModel):
    """Response model for notification log entries."""
    id: int
    appointment_id: int
    user_id: int
    user_name: str
    notification_type: str
    status: str
    message: Optional[str] = None
    sent_at: datetime
    appointment_time: Optional[datetime] = None

    model_config = {"from_attributes": True}


class NotificationLogStats(BaseModel):
    """Statistics for notification logs."""
    total_notifications: int
    successful_notifications: int
    failed_notifications: int
    email_notifications: int
    sms_notifications: int
    whatsapp_notifications: int
    console_notifications: int


@router.get(
    "/",
    response_model=List[NotificationLogResponse],
    summary="Get notification logs",
    description="Retrieve notification delivery history with pagination and filtering"
)
def get_notification_logs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Number of records to return"),
    notification_type: Optional[str] = Query(None, description="Filter by notification type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    user_id: Optional[int] = Query(None, description="Filter by user ID")
):
    """
    Get notification logs with optional filtering and pagination.
    
    Supports filtering by:
    - notification_type: email, sms, whatsapp, console
    - status: success, failed
    - user_id: specific user ID
    """
    try:
        # Build query with joins
        query = (
            db.query(models.NotificationLog)
            .join(models.User, models.NotificationLog.user_id == models.User.id)
            .join(models.Appointment, models.NotificationLog.appointment_id == models.Appointment.id)
        )
        
        # Apply filters
        if notification_type:
            query = query.filter(models.NotificationLog.notification_type == notification_type)
        
        if status:
            query = query.filter(models.NotificationLog.status == status)
            
        if user_id:
            query = query.filter(models.NotificationLog.user_id == user_id)
        
        # Order by most recent first
        query = query.order_by(desc(models.NotificationLog.sent_at))
        
        # Apply pagination
        logs = query.offset(skip).limit(limit).all()
        
        # Format response
        response_logs = []
        for log in logs:
            response_logs.append(NotificationLogResponse(
                id=log.id,
                appointment_id=log.appointment_id,
                user_id=log.user_id,
                user_name=log.user.name,
                notification_type=log.notification_type,
                status=log.status,
                message=log.message,
                sent_at=log.sent_at,
                appointment_time=log.appointment.appointment_time
            ))
        
        logger.info(
            "Retrieved %d notification logs (skip=%d, limit=%d, filters: type=%s, status=%s, user=%s)",
            len(response_logs), skip, limit, notification_type, status, user_id
        )
        
        return response_logs
        
    except Exception as exc:
        logger.error("Failed to retrieve notification logs: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve notification logs: {exc}"
        )


@router.get(
    "/stats",
    response_model=NotificationLogStats,
    summary="Get notification statistics",
    description="Get overall statistics for notification deliveries"
)
def get_notification_stats(db: Session = Depends(get_db)):
    """Get comprehensive notification delivery statistics."""
    try:
        # Get total counts
        total_notifications = db.query(models.NotificationLog).count()
        
        successful_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.status == "success")
            .count()
        )
        
        failed_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.status == "failed")
            .count()
        )
        
        # Get counts by type
        email_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.notification_type == "email")
            .count()
        )
        
        sms_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.notification_type == "sms")
            .count()
        )
        
        whatsapp_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.notification_type == "whatsapp")
            .count()
        )
        
        console_notifications = (
            db.query(models.NotificationLog)
            .filter(models.NotificationLog.notification_type == "console")
            .count()
        )
        
        stats = NotificationLogStats(
            total_notifications=total_notifications,
            successful_notifications=successful_notifications,
            failed_notifications=failed_notifications,
            email_notifications=email_notifications,
            sms_notifications=sms_notifications,
            whatsapp_notifications=whatsapp_notifications,
            console_notifications=console_notifications
        )
        
        logger.info(
            "Notification stats: total=%d, success=%d, failed=%d",
            total_notifications, successful_notifications, failed_notifications
        )
        
        return stats
        
    except Exception as exc:
        logger.error("Failed to get notification stats: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get notification statistics: {exc}"
        )