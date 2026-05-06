from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional


# ── Helpers ───────────────────────────────────────────────────────────────────

def _normalize_phone(phone: Optional[str]) -> Optional[str]:
    """
    Ensure phone numbers are in E.164 format.
    Bare 10-digit Indian numbers are prefixed with +91.
    Returns None if input is None or empty.
    """
    if not phone:
        return None
    p = phone.strip()
    if not p:
        return None
    if not p.startswith("+"):
        # Assume Indian number if no country code provided
        p = "+91" + p
    return p


# ── User schemas ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name:       str
    email:      Optional[str] = None   # required when preference == "email"
    phone:      Optional[str] = None   # required when preference == "sms" | "whatsapp"
    preference: str = "email"          # "email" | "sms" | "whatsapp" | "console"

    @field_validator("preference")
    @classmethod
    def validate_preference(cls, v: str) -> str:
        allowed = {"email", "sms", "whatsapp", "console"}
        if v.lower() not in allowed:
            raise ValueError(f"preference must be one of: {allowed}")
        return v.lower()

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)

    def validate_contact(self) -> None:
        """Call after construction to enforce preference-specific requirements."""
        if self.preference == "email" and not self.email:
            raise ValueError("email is required when preference is 'email'")
        if self.preference in ("sms", "whatsapp") and not self.phone:
            raise ValueError(f"phone is required when preference is '{self.preference}'")


class UserUpdate(BaseModel):
    """All fields optional — only provided fields are updated."""
    name:       Optional[str] = None
    email:      Optional[str] = None
    phone:      Optional[str] = None
    preference: Optional[str] = None

    @field_validator("preference")
    @classmethod
    def validate_preference(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"email", "sms", "whatsapp", "console"}
        if v.lower() not in allowed:
            raise ValueError(f"preference must be one of: {allowed}")
        return v.lower()

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class UserResponse(BaseModel):
    id:         int
    name:       str
    email:      Optional[str] = None
    phone:      Optional[str] = None
    preference: str

    model_config = {"from_attributes": True}


# ── Appointment schemas ───────────────────────────────────────────────────────

class AppointmentCreate(BaseModel):
    user_id:          int
    appointment_time: datetime
    status:           str = "scheduled"


class AppointmentUpdate(BaseModel):
    """
    Used by PUT /appointments/{id}.
    Both fields required — full replacement of mutable fields.
    Reminder state is always reset by the endpoint.
    """
    appointment_time: datetime   # ISO 8601 with timezone (frontend sends UTC)
    status:           str = "scheduled"


class AppointmentResponse(BaseModel):
    id:                 int
    user_id:            Optional[int] = None   # Optional — guards against legacy NULL rows
    appointment_time:   datetime
    status:             str
    reminded:           bool
    reminder_sent_time: Optional[datetime] = None
    reminder_type:      Optional[str] = None

    model_config = {"from_attributes": True}
