"""
SMS notification templates.

Concise SMS templates for appointment reminders and notifications.
SMS messages are kept short due to character limits and cost considerations.
"""

from datetime import datetime, timedelta


def get_appointment_reminder_sms(name: str, appointment_time: datetime, **kwargs) -> str:
    """
    Generate appointment reminder SMS template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        SMS message string
    """
    # Convert UTC to IST (UTC+5:30)
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%d/%m/%Y")
    formatted_time = ist_time.strftime("%I:%M %p")
    
    message = f"Reminder: Hi {name}, your appointment is scheduled on {formatted_date} at {formatted_time} IST. Please be on time. - Appointment System"
    
    return message


def get_reschedule_notification_sms(name: str, old_time: datetime, new_time: datetime, **kwargs) -> str:
    """
    Generate appointment reschedule SMS template.
    
    Args:
        name: User's name
        old_time: Previous appointment datetime (UTC)
        new_time: New appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        SMS message string
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    new_ist_time = new_time + ist_offset
    
    formatted_date = new_ist_time.strftime("%d/%m/%Y")
    formatted_time = new_ist_time.strftime("%I:%M %p")
    
    message = f"Update: Hi {name}, your appointment has been rescheduled to {formatted_date} at {formatted_time} IST. - Appointment System"
    
    return message


def get_appointment_confirmation_sms(name: str, appointment_time: datetime, **kwargs) -> str:
    """
    Generate appointment confirmation SMS template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        SMS message string
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%d/%m/%Y")
    formatted_time = ist_time.strftime("%I:%M %p")
    
    message = f"Confirmed: Hi {name}, your appointment is booked for {formatted_date} at {formatted_time} IST. We'll send a reminder. - Appointment System"
    
    return message


def get_appointment_cancellation_sms(name: str, appointment_time: datetime, **kwargs) -> str:
    """
    Generate appointment cancellation SMS template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        SMS message string
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%d/%m/%Y")
    formatted_time = ist_time.strftime("%I:%M %p")
    
    message = f"Cancelled: Hi {name}, your appointment on {formatted_date} at {formatted_time} IST has been cancelled. - Appointment System"
    
    return message


# SMS helper utilities
def format_sms_datetime(appointment_time: datetime) -> dict:
    """
    Helper function to format datetime for SMS (short format).
    
    Args:
        appointment_time: UTC datetime
        
    Returns:
        Dictionary with formatted date and time
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    return {
        "date": ist_time.strftime("%d/%m/%Y"),
        "time": ist_time.strftime("%I:%M %p"),
        "short_date": ist_time.strftime("%d/%m"),
        "day": ist_time.strftime("%a"),  # Mon, Tue, etc.
    }


def get_sms_character_count(message: str) -> dict:
    """
    Get SMS character count and segment information.
    
    Args:
        message: SMS message string
        
    Returns:
        Dictionary with character count and segment info
    """
    char_count = len(message)
    
    # Standard SMS is 160 characters per segment
    # Unicode SMS is 70 characters per segment
    segments = 1
    if char_count > 160:
        segments = (char_count // 160) + 1
    
    return {
        "character_count": char_count,
        "segments": segments,
        "is_long_sms": char_count > 160,
        "remaining_chars": 160 - (char_count % 160) if char_count <= 160 else 160 - (char_count % 160)
    }


def validate_sms_length(message: str, max_segments: int = 2) -> dict:
    """
    Validate SMS message length and provide recommendations.
    
    Args:
        message: SMS message string
        max_segments: Maximum allowed SMS segments
        
    Returns:
        Dictionary with validation results
    """
    info = get_sms_character_count(message)
    
    is_valid = info["segments"] <= max_segments
    
    return {
        **info,
        "is_valid": is_valid,
        "max_segments": max_segments,
        "recommendation": "Message is within limits" if is_valid else f"Consider shortening message (currently {info['segments']} segments, max {max_segments})"
    }