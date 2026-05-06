"""
Email notification templates.

Professional email templates for appointment reminders and notifications.
"""

from datetime import datetime
from typing import Dict, Any


def get_appointment_reminder_template(name: str, appointment_time: datetime, **kwargs) -> Dict[str, str]:
    """
    Generate professional appointment reminder email template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (will be formatted)
        **kwargs: Additional template variables
        
    Returns:
        Dictionary with 'subject' and 'body' keys
    """
    # Format the appointment time nicely
    formatted_date = appointment_time.strftime("%A, %B %d, %Y")
    formatted_time = appointment_time.strftime("%I:%M %p IST")
    
    subject = f"Appointment Reminder - {formatted_date}"
    
    body = f"""Hello {name},

This is a friendly reminder about your upcoming appointment.

📅 Appointment Details:
   Date: {formatted_date}
   Time: {formatted_time}

Please make sure to arrive on time. If you need to reschedule or cancel, please contact us as soon as possible.

Thank you for choosing our services.

Best regards,
Appointment Reminder System

---
This is an automated message. Please do not reply to this email.
"""
    
    return {
        "subject": subject,
        "body": body
    }


def get_reschedule_notification_template(name: str, old_time: datetime, new_time: datetime, **kwargs) -> Dict[str, str]:
    """
    Generate appointment reschedule notification email template.
    
    Args:
        name: User's name
        old_time: Previous appointment datetime
        new_time: New appointment datetime
        **kwargs: Additional template variables
        
    Returns:
        Dictionary with 'subject' and 'body' keys
    """
    # Format times
    old_formatted_date = old_time.strftime("%A, %B %d, %Y")
    old_formatted_time = old_time.strftime("%I:%M %p IST")
    
    new_formatted_date = new_time.strftime("%A, %B %d, %Y")
    new_formatted_time = new_time.strftime("%I:%M %p IST")
    
    subject = f"Appointment Rescheduled - New Date: {new_formatted_date}"
    
    body = f"""Hello {name},

Your appointment has been successfully rescheduled.

📅 Previous Appointment:
   Date: {old_formatted_date}
   Time: {old_formatted_time}

📅 New Appointment:
   Date: {new_formatted_date}
   Time: {new_formatted_time}

Please make note of your new appointment time. We look forward to seeing you then.

If you have any questions or need to make further changes, please contact us.

Best regards,
Appointment Reminder System

---
This is an automated message. Please do not reply to this email.
"""
    
    return {
        "subject": subject,
        "body": body
    }


def get_appointment_confirmation_template(name: str, appointment_time: datetime, **kwargs) -> Dict[str, str]:
    """
    Generate appointment confirmation email template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime
        **kwargs: Additional template variables
        
    Returns:
        Dictionary with 'subject' and 'body' keys
    """
    formatted_date = appointment_time.strftime("%A, %B %d, %Y")
    formatted_time = appointment_time.strftime("%I:%M %p IST")
    
    subject = f"Appointment Confirmed - {formatted_date}"
    
    body = f"""Hello {name},

Your appointment has been successfully scheduled and confirmed.

📅 Appointment Details:
   Date: {formatted_date}
   Time: {formatted_time}

We will send you a reminder closer to your appointment date.

If you need to reschedule or cancel, please contact us in advance.

Thank you for booking with us.

Best regards,
Appointment Reminder System

---
This is an automated message. Please do not reply to this email.
"""
    
    return {
        "subject": subject,
        "body": body
    }


# Template helper utilities
def format_appointment_time_ist(appointment_time: datetime) -> Dict[str, str]:
    """
    Helper function to format appointment time in IST.
    
    Args:
        appointment_time: UTC datetime
        
    Returns:
        Dictionary with formatted date and time
    """
    from datetime import timedelta
    
    # Convert UTC to IST (UTC+5:30)
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    return {
        "date": ist_time.strftime("%A, %B %d, %Y"),
        "time": ist_time.strftime("%I:%M %p IST"),
        "datetime": ist_time.strftime("%A, %B %d, %Y at %I:%M %p IST")
    }


def get_template_variables(name: str, appointment_time: datetime, **kwargs) -> Dict[str, Any]:
    """
    Get common template variables for all email templates.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime
        **kwargs: Additional variables
        
    Returns:
        Dictionary of template variables
    """
    time_info = format_appointment_time_ist(appointment_time)
    
    return {
        "name": name,
        "appointment_time": appointment_time,
        "formatted_date": time_info["date"],
        "formatted_time": time_info["time"],
        "formatted_datetime": time_info["datetime"],
        **kwargs
    }