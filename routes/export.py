"""
Export routes for generating CSV reports.

Provides endpoints to export users and appointments data as downloadable CSV files.
"""

import csv
import io
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database import get_db
from logger import get_logger
import models

router = APIRouter(prefix="/export", tags=["Export"])
logger = get_logger(__name__)


def _create_csv_response(data: list, filename: str) -> StreamingResponse:
    """
    Create a StreamingResponse with CSV data for download.
    
    Args:
        data: List of dictionaries containing the CSV data
        filename: Name of the file to download
        
    Returns:
        StreamingResponse with CSV content
    """
    if not data:
        # Return empty CSV with headers only
        if "users" in filename:
            data = [{"id": "", "name": "", "email": "", "phone": "", "preference": ""}]
        else:
            data = [{"id": "", "user_id": "", "appointment_time": "", "status": "", "reminded": "", "created_at": ""}]
    
    # Create CSV in memory
    output = io.StringIO()
    if data:
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        if not (len(data) == 1 and all(v == "" for v in data[0].values())):
            # Only write rows if we have actual data (not just empty headers)
            writer.writerows(data)
    
    output.seek(0)
    
    # Create streaming response
    response = StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Content-Type": "text/csv; charset=utf-8"
        }
    )
    
    return response


@router.get(
    "/users",
    summary="Export users as CSV",
    description="Download all users data as a CSV file"
)
def export_users(db: Session = Depends(get_db)):
    """
    Export all users to CSV format.
    
    Returns a downloadable CSV file with columns:
    - id: User ID
    - name: User name
    - email: User email address
    - phone: User phone number
    - preference: Notification preference (email/sms/whatsapp/console)
    """
    try:
        users = db.query(models.User).all()
        
        # Convert to list of dictionaries
        users_data = []
        for user in users:
            users_data.append({
                "id": user.id,
                "name": user.name,
                "email": user.email or "",
                "phone": user.phone or "",
                "preference": user.preference
            })
        
        logger.info("Exporting %d users to CSV", len(users_data))
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"users_report_{timestamp}.csv"
        
        return _create_csv_response(users_data, filename)
        
    except Exception as exc:
        logger.error("Failed to export users: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {exc}"
        )


@router.get(
    "/appointments",
    summary="Export appointments as CSV", 
    description="Download all appointments data as a CSV file"
)
def export_appointments(db: Session = Depends(get_db)):
    """
    Export all appointments to CSV format.
    
    Returns a downloadable CSV file with columns:
    - id: Appointment ID
    - user_id: Associated user ID
    - appointment_time: Scheduled appointment time (UTC)
    - status: Appointment status (scheduled/cancelled)
    - reminded: Whether reminder was sent (True/False)
    - created_at: When appointment was created (simulated as current time)
    """
    try:
        appointments = db.query(models.Appointment).all()
        
        # Convert to list of dictionaries
        appointments_data = []
        for appt in appointments:
            appointments_data.append({
                "id": appt.id,
                "user_id": appt.user_id or "",
                "appointment_time": appt.appointment_time.isoformat() if appt.appointment_time else "",
                "status": appt.status,
                "reminded": appt.reminded,
                "created_at": datetime.utcnow().isoformat()  # Simulated created_at
            })
        
        logger.info("Exporting %d appointments to CSV", len(appointments_data))
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"appointments_report_{timestamp}.csv"
        
        return _create_csv_response(appointments_data, filename)
        
    except Exception as exc:
        logger.error("Failed to export appointments: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {exc}"
        )