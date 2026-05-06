"""
Production-ready WhatsApp notification service using Twilio WhatsApp Sandbox with templates.

This service provides reliable WhatsApp messaging functionality with proper error handling,
phone number normalization, and professional message templates.

Required environment variables:
    TWILIO_ACCOUNT_SID - Twilio Account SID
    TWILIO_AUTH_TOKEN - Twilio Auth Token

WhatsApp Sandbox Setup:
    1. Send "join <sandbox-word>" to whatsapp:+14155238886
    2. Find your sandbox word at: https://console.twilio.com/us1/develop/sms/try-it-out/whatsapp-learn
    3. Each recipient must join the sandbox before receiving messages

Usage:
    from services.whatsapp_service import send_whatsapp_reminder
    success = send_whatsapp_reminder("+919876543210", "John Doe", datetime.now())
"""

import re
from datetime import datetime, timedelta
from typing import Optional

from config import settings
from logger import get_logger
from services.templates.whatsapp_templates import (
    get_appointment_reminder_whatsapp,
    get_reschedule_notification_whatsapp,
    get_appointment_confirmation_whatsapp,
    get_whatsapp_message_info
)

logger = get_logger(__name__)

# Twilio WhatsApp Sandbox number (fixed)
TWILIO_WHATSAPP_FROM = "whatsapp:+14155238886"


class WhatsAppServiceError(Exception):
    """Custom exception for WhatsApp service errors."""
    pass


def _normalize_phone_number(phone_number: str) -> str:
    """
    Normalize phone number to E.164 format for WhatsApp.
    
    Automatically adds +91 country code for Indian numbers if missing.
    
    Args:
        phone_number: Raw phone number string
        
    Returns:
        Normalized phone number in E.164 format
        
    Raises:
        WhatsAppServiceError: If phone number is invalid
    """
    if not phone_number or not isinstance(phone_number, str):
        raise WhatsAppServiceError("Phone number cannot be empty")
    
    # Remove all non-digit characters except +
    clean_number = re.sub(r'[^\d+]', '', phone_number.strip())
    
    if not clean_number:
        raise WhatsAppServiceError("Invalid phone number format")
    
    # Add +91 if no country code present
    if not clean_number.startswith('+'):
        if clean_number.startswith('91') and len(clean_number) == 12:
            # Already has 91 prefix
            clean_number = '+' + clean_number
        elif len(clean_number) == 10:
            # Indian mobile number without country code
            clean_number = '+91' + clean_number
        else:
            # Assume Indian number and add +91
            clean_number = '+91' + clean_number
            
    # Validate final format
    if not re.match(r'^\+\d{10,15}$', clean_number):
        raise WhatsAppServiceError(f"Invalid phone number format: {clean_number}")
        
    return clean_number


def _validate_twilio_config() -> tuple[str, str]:
    """
    Validate Twilio configuration from environment variables.
    
    Returns:
        Tuple of (account_sid, auth_token)
        
    Raises:
        WhatsAppServiceError: If configuration is invalid or missing
    """
    account_sid = settings.TWILIO_ACCOUNT_SID
    auth_token = settings.TWILIO_AUTH_TOKEN
    
    if not account_sid:
        raise WhatsAppServiceError("TWILIO_ACCOUNT_SID environment variable is required")
        
    if not auth_token:
        raise WhatsAppServiceError("TWILIO_AUTH_TOKEN environment variable is required")
        
    return account_sid, auth_token


def send_whatsapp_reminder(to_number: str, user_name: str, appointment_time: datetime) -> bool:
    """
    Send appointment reminder via WhatsApp using Twilio Sandbox with professional templates.
    
    This function handles all aspects of WhatsApp messaging including:
    - Phone number normalization (auto-adds +91 for Indian numbers)
    - Twilio client initialization
    - Message formatting using rich templates
    - Comprehensive error handling
    - Uses only body parameter (no ContentSid or templates)
    
    Args:
        to_number: Recipient phone number (will be normalized to E.164)
        user_name: Name of the user for personalization
        appointment_time: Appointment datetime (assumed to be in UTC)
        
    Returns:
        bool: True if WhatsApp message sent successfully, False otherwise
        
    Note:
        Recipients must join the WhatsApp sandbox before receiving messages.
        Send "join <sandbox-word>" to +14155238886 on WhatsApp.
        
    Example:
        >>> success = send_whatsapp_reminder("9876543210", "John Doe", datetime.now())
        >>> if success:
        ...     print("WhatsApp message sent successfully")
    """
    try:
        # Validate Twilio configuration
        account_sid, auth_token = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        # Generate WhatsApp message using template
        message_body = get_appointment_reminder_whatsapp(
            name=user_name,
            appointment_time=appointment_time
        )
        
        # Validate message info
        message_info = get_whatsapp_message_info(message_body)
        if not message_info["is_within_limit"]:
            logger.warning(
                "WhatsApp message too long for %s: %s characters (limit: 4096)",
                normalized_number, message_info["character_count"]
            )
        
        # Format WhatsApp number (add whatsapp: prefix)
        whatsapp_to = f"whatsapp:{normalized_number}"
        
        # Import Twilio client (lazy import for better startup performance)
        try:
            from twilio.rest import Client
            from twilio.base.exceptions import TwilioRestException
        except ImportError as e:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client
        client = Client(account_sid, auth_token)
        
        # Send WhatsApp message using only body parameter
        message = client.messages.create(
            body=message_body,
            from_=TWILIO_WHATSAPP_FROM,
            to=whatsapp_to
        )
        
        logger.info(
            "WhatsApp message sent successfully to %s (Message SID: %s, Length: %s chars)",
            normalized_number, message.sid, len(message_body)
        )
        
        return True
        
    except WhatsAppServiceError as e:
        logger.error("WhatsApp service configuration error: %s", str(e))
        return False
        
    except Exception as e:
        # Handle Twilio-specific errors
        if 'TwilioRestException' in str(type(e)):
            logger.error(
                "Twilio WhatsApp API error sending message to %s: %s. "
                "Common causes: recipient not joined sandbox, invalid credentials, "
                "or phone number format issues.",
                to_number, str(e)
            )
        else:
            logger.error(
                "Unexpected error sending WhatsApp message to %s: %s",
                to_number, str(e)
            )
        return False


def send_whatsapp_reschedule(to_number: str, user_name: str, old_time: datetime, new_time: datetime) -> bool:
    """
    Send appointment reschedule notification via WhatsApp.
    
    Args:
        to_number: Recipient phone number
        user_name: Name of the user
        old_time: Previous appointment datetime
        new_time: New appointment datetime
        
    Returns:
        bool: True if WhatsApp message sent successfully, False otherwise
    """
    try:
        # Validate Twilio configuration
        account_sid, auth_token = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        # Generate WhatsApp message using template
        message_body = get_reschedule_notification_whatsapp(
            name=user_name,
            old_time=old_time,
            new_time=new_time
        )
        
        # Format WhatsApp number
        whatsapp_to = f"whatsapp:{normalized_number}"
        
        # Import Twilio client
        try:
            from twilio.rest import Client
        except ImportError:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client and send message
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=TWILIO_WHATSAPP_FROM,
            to=whatsapp_to
        )
        
        logger.info(
            "WhatsApp reschedule message sent successfully to %s (Message SID: %s)",
            normalized_number, message.sid
        )
        
        return True
        
    except Exception as e:
        logger.error("Error sending WhatsApp reschedule message to %s: %s", to_number, str(e))
        return False


def send_whatsapp_confirmation(to_number: str, user_name: str, appointment_time: datetime) -> bool:
    """
    Send appointment confirmation via WhatsApp.
    
    Args:
        to_number: Recipient phone number
        user_name: Name of the user
        appointment_time: Appointment datetime
        
    Returns:
        bool: True if WhatsApp message sent successfully, False otherwise
    """
    try:
        # Validate Twilio configuration
        account_sid, auth_token = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        # Generate WhatsApp message using template
        message_body = get_appointment_confirmation_whatsapp(
            name=user_name,
            appointment_time=appointment_time
        )
        
        # Format WhatsApp number
        whatsapp_to = f"whatsapp:{normalized_number}"
        
        # Import Twilio client
        try:
            from twilio.rest import Client
        except ImportError:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client and send message
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=TWILIO_WHATSAPP_FROM,
            to=whatsapp_to
        )
        
        logger.info(
            "WhatsApp confirmation message sent successfully to %s (Message SID: %s)",
            normalized_number, message.sid
        )
        
        return True
        
    except Exception as e:
        logger.error("Error sending WhatsApp confirmation message to %s: %s", to_number, str(e))
        return False
