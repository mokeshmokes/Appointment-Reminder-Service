"""
Production-ready SMS notification service using Twilio with templates.

This service provides reliable SMS functionality with proper error handling,
phone number normalization, and professional message templates.

Required environment variables:
    TWILIO_ACCOUNT_SID - Twilio Account SID
    TWILIO_AUTH_TOKEN - Twilio Auth Token  
    TWILIO_FROM_NUMBER - Twilio phone number (E.164 format)

Usage:
    from services.sms_service import send_reminder_sms
    success = send_reminder_sms("+919876543210", "John Doe", datetime.now())
"""

import os
import re
from datetime import datetime, timedelta
from typing import Optional

from config import settings
from logger import get_logger
from services.templates.sms_templates import (
    get_appointment_reminder_sms,
    get_reschedule_notification_sms,
    get_appointment_confirmation_sms,
    validate_sms_length
)

logger = get_logger(__name__)


class SMSServiceError(Exception):
    """Custom exception for SMS service errors."""
    pass


def _normalize_phone_number(phone_number: str) -> str:
    """
    Normalize phone number to E.164 format.
    
    Automatically adds +91 country code for Indian numbers if missing.
    
    Args:
        phone_number: Raw phone number string
        
    Returns:
        Normalized phone number in E.164 format
        
    Raises:
        SMSServiceError: If phone number is invalid
    """
    if not phone_number or not isinstance(phone_number, str):
        raise SMSServiceError("Phone number cannot be empty")
    
    # Remove all non-digit characters except +
    clean_number = re.sub(r'[^\d+]', '', phone_number.strip())
    
    if not clean_number:
        raise SMSServiceError("Invalid phone number format")
    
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
        raise SMSServiceError(f"Invalid phone number format: {clean_number}")
        
    return clean_number


def _validate_twilio_config() -> tuple[str, str, str]:
    """
    Validate Twilio configuration from environment variables.
    
    Returns:
        Tuple of (account_sid, auth_token, from_number)
        
    Raises:
        SMSServiceError: If configuration is invalid or missing
    """
    account_sid = settings.TWILIO_ACCOUNT_SID
    auth_token = settings.TWILIO_AUTH_TOKEN  
    from_number = settings.TWILIO_FROM_NUMBER
    
    if not account_sid:
        raise SMSServiceError("TWILIO_ACCOUNT_SID environment variable is required")
        
    if not auth_token:
        raise SMSServiceError("TWILIO_AUTH_TOKEN environment variable is required")
        
    if not from_number:
        raise SMSServiceError("TWILIO_FROM_NUMBER environment variable is required")
        
    return account_sid, auth_token, from_number


def send_reminder_sms(to_number: str, user_name: str, appointment_time: datetime) -> bool:
    """
    Send appointment reminder SMS via Twilio using professional templates.
    
    This function handles all aspects of SMS sending including:
    - Phone number normalization (auto-adds +91 for Indian numbers)
    - Twilio client initialization
    - Message formatting using templates
    - Comprehensive error handling
    
    Args:
        to_number: Recipient phone number (will be normalized to E.164)
        user_name: Name of the user for personalization
        appointment_time: Appointment datetime (assumed to be in UTC)
        
    Returns:
        bool: True if SMS sent successfully, False otherwise
        
    Example:
        >>> success = send_reminder_sms("9876543210", "John Doe", datetime.now())
        >>> if success:
        ...     print("SMS sent successfully")
    """
    # Validate inputs
    if not to_number:
        logger.error("SMS sending failed: Phone number is empty or None")
        return False
        
    if not isinstance(to_number, str):
        logger.error("SMS sending failed: Phone number must be a string, got %s", type(to_number))
        return False
        
    # Check if phone number looks like a name (contains only letters and spaces)
    if to_number.replace(' ', '').isalpha():
        logger.error("SMS sending failed: Phone number appears to be a name: '%s'", to_number)
        return False
    
    try:
        # Validate Twilio configuration
        account_sid, auth_token, from_number = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        logger.info("Sending SMS to %s (normalized from %s)", normalized_number, to_number)
        
        # Generate SMS message using template
        message_body = get_appointment_reminder_sms(
            name=user_name,
            appointment_time=appointment_time
        )
        
        # Validate message length
        validation = validate_sms_length(message_body)
        if not validation["is_valid"]:
            logger.warning(
                "SMS message too long for %s: %s characters (%s segments). %s",
                normalized_number, validation["character_count"], 
                validation["segments"], validation["recommendation"]
            )
        
        # Import Twilio client (lazy import for better startup performance)
        try:
            from twilio.rest import Client
            from twilio.base.exceptions import TwilioRestException
        except ImportError as e:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client
        client = Client(account_sid, auth_token)
        
        # Send SMS
        message = client.messages.create(
            body=message_body,
            from_=from_number,
            to=normalized_number
        )
        
        logger.info(
            "SMS sent successfully to %s (Message SID: %s, Length: %s chars)",
            normalized_number, message.sid, len(message_body)
        )
        
        return True
        
    except SMSServiceError as e:
        logger.error("SMS service configuration error for %s: %s", to_number, str(e))
        return False
        
    except Exception as e:
        # Handle Twilio-specific errors
        if 'TwilioRestException' in str(type(e)):
            error_msg = str(e)
            
            # Handle specific Twilio error codes
            if '21608' in error_msg or 'unverified' in error_msg.lower():
                logger.error(
                    "Twilio trial account limitation: Cannot send SMS to unverified number %s. "
                    "Either verify the number at twilio.com/user/account/phone-numbers/verified "
                    "or upgrade to a paid Twilio account.",
                    to_number
                )
            elif '21614' in error_msg or 'invalid' in error_msg.lower():
                logger.error(
                    "Invalid phone number format for SMS: %s. Error: %s",
                    to_number, error_msg
                )
            elif '21610' in error_msg or 'blacklisted' in error_msg.lower():
                logger.error(
                    "Phone number %s is blacklisted or opted out of SMS. Error: %s",
                    to_number, error_msg
                )
            else:
                logger.error(
                    "Twilio API error sending SMS to %s: %s. "
                    "Check account balance, phone number validity, and credentials.",
                    to_number, error_msg
                )
        else:
            logger.error(
                "Unexpected error sending SMS to %s: %s",
                to_number, str(e)
            )
        return False


def send_reschedule_sms(to_number: str, user_name: str, old_time: datetime, new_time: datetime) -> bool:
    """
    Send appointment reschedule notification SMS.
    
    Args:
        to_number: Recipient phone number
        user_name: Name of the user
        old_time: Previous appointment datetime
        new_time: New appointment datetime
        
    Returns:
        bool: True if SMS sent successfully, False otherwise
    """
    try:
        # Validate Twilio configuration
        account_sid, auth_token, from_number = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        # Generate SMS message using template
        message_body = get_reschedule_notification_sms(
            name=user_name,
            old_time=old_time,
            new_time=new_time
        )
        
        # Import Twilio client
        try:
            from twilio.rest import Client
        except ImportError:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client and send SMS
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=from_number,
            to=normalized_number
        )
        
        logger.info(
            "Reschedule SMS sent successfully to %s (Message SID: %s)",
            normalized_number, message.sid
        )
        
        return True
        
    except Exception as e:
        logger.error("Error sending reschedule SMS to %s: %s", to_number, str(e))
        return False


def send_confirmation_sms(to_number: str, user_name: str, appointment_time: datetime) -> bool:
    """
    Send appointment confirmation SMS.
    
    Args:
        to_number: Recipient phone number
        user_name: Name of the user
        appointment_time: Appointment datetime
        
    Returns:
        bool: True if SMS sent successfully, False otherwise
    """
    try:
        # Validate Twilio configuration
        account_sid, auth_token, from_number = _validate_twilio_config()
        
        # Normalize phone number
        normalized_number = _normalize_phone_number(to_number)
        
        # Generate SMS message using template
        message_body = get_appointment_confirmation_sms(
            name=user_name,
            appointment_time=appointment_time
        )
        
        # Import Twilio client
        try:
            from twilio.rest import Client
        except ImportError:
            logger.error("Twilio SDK not installed. Install with: pip install twilio")
            return False
            
        # Initialize Twilio client and send SMS
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=from_number,
            to=normalized_number
        )
        
        logger.info(
            "Confirmation SMS sent successfully to %s (Message SID: %s)",
            normalized_number, message.sid
        )
        
        return True
        
    except Exception as e:
        logger.error("Error sending confirmation SMS to %s: %s", to_number, str(e))
        return False
