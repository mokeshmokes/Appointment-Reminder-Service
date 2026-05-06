"""
Analytics routes for admin dashboard.

Provides statistical data and insights for the appointment system.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from pydantic import BaseModel

from database import get_db
from logger import get_logger
import models

router = APIRouter(prefix="/admin", tags=["Analytics"])
logger = get_logger(__name__)


class AdminStatsResponse(BaseModel):
    """Response model for admin statistics."""
    total_users: int
    total_appointments: int
    completed_appointments: int
    pending_appointments: int
    cancelled_appointments: int
    reminders_sent: int
    sms_sent: int
    email_sent: int
    whatsapp_sent: int
    failed_reminders: int


class AppointmentStatusStats(BaseModel):
    """Appointment status breakdown."""
    scheduled: int
    cancelled: int
    completed: int


class ReminderTypeStats(BaseModel):
    """Reminder type breakdown."""
    email: int
    sms: int
    whatsapp: int
    console: int
    failed: int
    missed: int


@router.get(
    "/stats",
    response_model=AdminStatsResponse,
    summary="Get admin dashboard statistics",
    description="Retrieve comprehensive statistics for the admin dashboard"
)
def get_admin_stats(db: Session = Depends(get_db)):
    """
    Get comprehensive admin dashboard statistics.
    
    Returns statistics including:
    - User counts
    - Appointment counts by status
    - Reminder counts by type
    - Success/failure rates
    """
    try:
        logger.info("Generating admin dashboard statistics")
        
        # Get total users
        total_users = db.query(models.User).count()
        
        # Get total appointments
        total_appointments = db.query(models.Appointment).count()
        
        # Get appointment counts by status
        appointment_stats = (
            db.query(
                models.Appointment.status,
                func.count(models.Appointment.id).label('count')
            )
            .group_by(models.Appointment.status)
            .all()
        )
        
        # Convert to dictionary for easy access
        status_counts = {stat.status: stat.count for stat in appointment_stats}
        completed_appointments = status_counts.get('completed', 0)
        pending_appointments = status_counts.get('scheduled', 0)
        cancelled_appointments = status_counts.get('cancelled', 0)
        
        # Get reminder statistics
        reminder_stats = (
            db.query(
                models.Appointment.reminder_type,
                func.count(models.Appointment.id).label('count')
            )
            .filter(models.Appointment.reminded == True)  # noqa: E712
            .group_by(models.Appointment.reminder_type)
            .all()
        )
        
        # Convert to dictionary
        reminder_counts = {stat.reminder_type: stat.count for stat in reminder_stats if stat.reminder_type}
        
        # Calculate totals
        email_sent = reminder_counts.get('email', 0)
        sms_sent = reminder_counts.get('sms', 0)
        whatsapp_sent = reminder_counts.get('whatsapp', 0)
        console_sent = reminder_counts.get('console', 0)
        failed_reminders = reminder_counts.get('failed', 0) + reminder_counts.get('missed', 0)
        
        reminders_sent = email_sent + sms_sent + whatsapp_sent + console_sent
        
        stats = AdminStatsResponse(
            total_users=total_users,
            total_appointments=total_appointments,
            completed_appointments=completed_appointments,
            pending_appointments=pending_appointments,
            cancelled_appointments=cancelled_appointments,
            reminders_sent=reminders_sent,
            sms_sent=sms_sent,
            email_sent=email_sent,
            whatsapp_sent=whatsapp_sent,
            failed_reminders=failed_reminders
        )
        
        logger.info(
            "Admin stats generated: %d users, %d appointments, %d reminders sent",
            total_users, total_appointments, reminders_sent
        )
        
        return stats
        
    except Exception as exc:
        logger.error("Failed to generate admin stats: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Statistics generation failed: {exc}"
        )


@router.get(
    "/stats/appointments",
    response_model=AppointmentStatusStats,
    summary="Get appointment status breakdown",
    description="Get detailed breakdown of appointments by status"
)
def get_appointment_stats(db: Session = Depends(get_db)):
    """Get detailed appointment status statistics for charts."""
    try:
        stats = (
            db.query(
                models.Appointment.status,
                func.count(models.Appointment.id).label('count')
            )
            .group_by(models.Appointment.status)
            .all()
        )
        
        status_counts = {stat.status: stat.count for stat in stats}
        
        return AppointmentStatusStats(
            scheduled=status_counts.get('scheduled', 0),
            cancelled=status_counts.get('cancelled', 0),
            completed=status_counts.get('completed', 0)
        )
        
    except Exception as exc:
        logger.error("Failed to get appointment stats: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Appointment statistics failed: {exc}"
        )


@router.get(
    "/stats/reminders",
    response_model=ReminderTypeStats,
    summary="Get reminder type breakdown",
    description="Get detailed breakdown of reminders by type"
)
def get_reminder_stats(db: Session = Depends(get_db)):
    """Get detailed reminder type statistics for charts."""
    try:
        stats = (
            db.query(
                models.Appointment.reminder_type,
                func.count(models.Appointment.id).label('count')
            )
            .filter(models.Appointment.reminded == True)  # noqa: E712
            .group_by(models.Appointment.reminder_type)
            .all()
        )
        
        reminder_counts = {stat.reminder_type: stat.count for stat in stats if stat.reminder_type}
        
        return ReminderTypeStats(
            email=reminder_counts.get('email', 0),
            sms=reminder_counts.get('sms', 0),
            whatsapp=reminder_counts.get('whatsapp', 0),
            console=reminder_counts.get('console', 0),
            failed=reminder_counts.get('failed', 0),
            missed=reminder_counts.get('missed', 0)
        )
        
    except Exception as exc:
        logger.error("Failed to get reminder stats: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Reminder statistics failed: {exc}"
        )