"""
WhatsApp notification templates.

Rich WhatsApp templates with emojis and formatting for appointment reminders.
WhatsApp supports longer messages and rich formatting compared to SMS.
"""

from datetime import datetime, timedelta


def get_appointment_reminder_whatsapp(name: str, appointment_time: datetime, **kwargs) -> str:
    """
    Generate appointment reminder WhatsApp template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        WhatsApp message string with rich formatting
    """
    # Convert UTC to IST (UTC+5:30)
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%A, %B %d, %Y")
    formatted_time = ist_time.strftime("%I:%M %p IST")
    
    message = f"""Hello {name}! 👋

🔔 *Appointment Reminder*

📅 *Date & Time:* {formatted_date} at {formatted_time}

Please be available on time. If you need to reschedule, contact us as soon as possible.

Thank you! 😊

— Appointment Reminder System"""
    
    return message


def get_reschedule_notification_whatsapp(name: str, old_time: datetime, new_time: datetime, **kwargs) -> str:
    """
    Generate appointment reschedule WhatsApp template.
    
    Args:
        name: User's name
        old_time: Previous appointment datetime (UTC)
        new_time: New appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        WhatsApp message string with rich formatting
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    old_ist_time = old_time + ist_offset
    new_ist_time = new_time + ist_offset
    
    old_formatted = old_ist_time.strftime("%A, %B %d, %Y at %I:%M %p IST")
    new_formatted = new_ist_time.strftime("%A, %B %d, %Y at %I:%M %p IST")
    
    message = f"""Hello {name}! 👋

🔄 *Appointment Rescheduled*

❌ *Previous:* {old_formatted}
✅ *New Time:* {new_formatted}

Please make note of your new appointment time. We look forward to seeing you then! 😊

— Appointment Reminder System"""
    
    return message


def get_appointment_confirmation_whatsapp(name: str, appointment_time: datetime, **kwargs) -> str:
    """
    Generate appointment confirmation WhatsApp template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        **kwargs: Additional template variables
        
    Returns:
        WhatsApp message string with rich formatting
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%A, %B %d, %Y")
    formatted_time = ist_time.strftime("%I:%M %p IST")
    
    message = f"""Hello {name}! 👋

✅ *Appointment Confirmed*

📅 *Date & Time:* {formatted_date} at {formatted_time}

Your appointment has been successfully booked. We'll send you a reminder closer to the date.

Thank you for choosing our services! 😊

— Appointment Reminder System"""
    
    return message


def get_appointment_cancellation_whatsapp(name: str, appointment_time: datetime, reason: str = None, **kwargs) -> str:
    """
    Generate appointment cancellation WhatsApp template.
    
    Args:
        name: User's name
        appointment_time: Appointment datetime (UTC)
        reason: Optional cancellation reason
        **kwargs: Additional template variables
        
    Returns:
        WhatsApp message string with rich formatting
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    formatted_date = ist_time.strftime("%A, %B %d, %Y")
    formatted_time = ist_time.strftime("%I:%M %p IST")
    
    message = f"""Hello {name}! 👋

❌ *Appointment Cancelled*

📅 *Cancelled Appointment:* {formatted_date} at {formatted_time}"""
    
    if reason:
        message += f"\n\n*Reason:* {reason}"
    
    message += f"""

If you'd like to reschedule, please contact us.

Thank you for your understanding.

— Appointment Reminder System"""
    
    return message


# WhatsApp helper utilities
def format_whatsapp_datetime(appointment_time: datetime) -> dict:
    """
    Helper function to format datetime for WhatsApp (rich format).
    
    Args:
        appointment_time: UTC datetime
        
    Returns:
        Dictionary with formatted date and time
    """
    # Convert UTC to IST
    ist_offset = timedelta(hours=5, minutes=30)
    ist_time = appointment_time + ist_offset
    
    return {
        "full_date": ist_time.strftime("%A, %B %d, %Y"),
        "time": ist_time.strftime("%I:%M %p IST"),
        "short_date": ist_time.strftime("%d/%m/%Y"),
        "day_name": ist_time.strftime("%A"),
        "month_name": ist_time.strftime("%B"),
        "formatted_datetime": ist_time.strftime("%A, %B %d, %Y at %I:%M %p IST")
    }


def add_whatsapp_formatting(text: str, bold: bool = False, italic: bool = False) -> str:
    """
    Add WhatsApp formatting to text.
    
    Args:
        text: Text to format
        bold: Make text bold (*text*)
        italic: Make text italic (_text_)
        
    Returns:
        Formatted text string
    """
    if bold:
        text = f"*{text}*"
    if italic:
        text = f"_{text}_"
    
    return text


def get_whatsapp_message_info(message: str) -> dict:
    """
    Get WhatsApp message information and statistics.
    
    Args:
        message: WhatsApp message string
        
    Returns:
        Dictionary with message info
    """
    char_count = len(message)
    line_count = message.count('\n') + 1
    word_count = len(message.split())
    
    # WhatsApp has a 4096 character limit per message
    is_within_limit = char_count <= 4096
    
    return {
        "character_count": char_count,
        "line_count": line_count,
        "word_count": word_count,
        "is_within_limit": is_within_limit,
        "remaining_chars": 4096 - char_count,
        "has_emojis": any(ord(char) > 127 for char in message),
        "has_formatting": '*' in message or '_' in message
    }