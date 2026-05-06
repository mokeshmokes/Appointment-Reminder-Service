"""
Email notification service.
Sends HTML + plain-text appointment reminder emails via SMTP using templates.

Required .env keys:
    EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASSWORD, EMAIL_FROM
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from config import settings
from logger import get_logger
from services.templates.email_templates import (
    get_appointment_reminder_template,
    get_reschedule_notification_template,
    get_appointment_confirmation_template
)

logger = get_logger(__name__)


def _create_html_from_plain_text(plain_text: str, subject: str) -> str:
    """
    Convert plain text email to HTML format with professional styling.
    
    Args:
        plain_text: Plain text email body
        subject: Email subject for header
        
    Returns:
        HTML formatted email body
    """
    # Convert line breaks to HTML
    html_body = plain_text.replace('\n', '<br>')
    
    # Add professional HTML wrapper
    html_template = f"""
    <html>
      <body style="font-family:Arial,sans-serif;color:#333;max-width:600px;margin:auto;line-height:1.6;">
        <div style="background:#4A90D9;padding:24px 32px;border-radius:8px 8px 0 0;">
          <h2 style="color:#fff;margin:0;">{subject}</h2>
        </div>
        <div style="background:#f9f9f9;padding:24px 32px;border-radius:0 0 8px 8px;
                    border:1px solid #e0e0e0;border-top:none;">
          {html_body}
          <hr style="border:none;border-top:1px solid #e0e0e0;margin:24px 0;"/>
          <p style="color:#aaa;font-size:12px;margin:0;">
            This is an automated message. Please do not reply to this email.
          </p>
        </div>
      </body>
    </html>
    """
    
    return html_template


def send_reminder_email(
    to_email: str,
    user_name: str,
    appointment_time: datetime,
) -> bool:
    """
    Send an appointment reminder email using professional templates.

    Returns:
        True  — email delivered successfully
        False — credentials missing or SMTP error (logged, never raises)
    """
    if not settings.EMAIL_USER or not settings.EMAIL_PASSWORD:
        logger.warning(
            "Email credentials not configured (EMAIL_USER / EMAIL_PASSWORD). "
            "Skipping email for %s.", to_email
        )
        return False

    try:
        # Generate email content using template
        email_content = get_appointment_reminder_template(
            name=user_name,
            appointment_time=appointment_time
        )
        
        subject = email_content["subject"]
        plain_body = email_content["body"]
        html_body = _create_html_from_plain_text(plain_body, "Appointment Reminder 🗓️")

        # Create email message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM or settings.EMAIL_USER
        msg["To"] = to_email
        msg.attach(MIMEText(plain_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        # Send email
        with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
            server.sendmail(msg["From"], to_email, msg.as_string())

        logger.info("✅ Email reminder sent → %s (subject: %s)", to_email, subject)
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "❌ SMTP authentication failed for %s. "
            "Check EMAIL_USER / EMAIL_PASSWORD in .env.", settings.EMAIL_USER
        )
        return False
    except smtplib.SMTPConnectError as exc:
        logger.error("❌ Could not connect to SMTP server %s:%s — %s",
                     settings.EMAIL_HOST, settings.EMAIL_PORT, exc)
        return False
    except smtplib.SMTPException as exc:
        logger.error("❌ SMTP error sending to %s: %s", to_email, exc)
        return False
    except Exception as exc:
        logger.error("❌ Unexpected error sending email to %s: %s", to_email, exc)
        return False


def send_reschedule_email(
    to_email: str,
    user_name: str,
    old_time: datetime,
    new_time: datetime,
) -> bool:
    """
    Send an appointment reschedule notification email.

    Returns:
        True  — email delivered successfully
        False — credentials missing or SMTP error (logged, never raises)
    """
    if not settings.EMAIL_USER or not settings.EMAIL_PASSWORD:
        logger.warning(
            "Email credentials not configured. Skipping reschedule email for %s.", to_email
        )
        return False

    try:
        # Generate email content using template
        email_content = get_reschedule_notification_template(
            name=user_name,
            old_time=old_time,
            new_time=new_time
        )
        
        subject = email_content["subject"]
        plain_body = email_content["body"]
        html_body = _create_html_from_plain_text(plain_body, "Appointment Rescheduled 🔄")

        # Create email message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM or settings.EMAIL_USER
        msg["To"] = to_email
        msg.attach(MIMEText(plain_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        # Send email
        with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
            server.sendmail(msg["From"], to_email, msg.as_string())

        logger.info("✅ Reschedule email sent → %s (subject: %s)", to_email, subject)
        return True

    except Exception as exc:
        logger.error("❌ Error sending reschedule email to %s: %s", to_email, exc)
        return False


def send_confirmation_email(
    to_email: str,
    user_name: str,
    appointment_time: datetime,
) -> bool:
    """
    Send an appointment confirmation email.

    Returns:
        True  — email delivered successfully
        False — credentials missing or SMTP error (logged, never raises)
    """
    if not settings.EMAIL_USER or not settings.EMAIL_PASSWORD:
        logger.warning(
            "Email credentials not configured. Skipping confirmation email for %s.", to_email
        )
        return False

    try:
        # Generate email content using template
        email_content = get_appointment_confirmation_template(
            name=user_name,
            appointment_time=appointment_time
        )
        
        subject = email_content["subject"]
        plain_body = email_content["body"]
        html_body = _create_html_from_plain_text(plain_body, "Appointment Confirmed ✅")

        # Create email message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM or settings.EMAIL_USER
        msg["To"] = to_email
        msg.attach(MIMEText(plain_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        # Send email
        with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
            server.sendmail(msg["From"], to_email, msg.as_string())

        logger.info("✅ Confirmation email sent → %s (subject: %s)", to_email, subject)
        return True

    except Exception as exc:
        logger.error("❌ Error sending confirmation email to %s: %s", to_email, exc)
        return False
