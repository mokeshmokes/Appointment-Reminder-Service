from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String, nullable=False)
    email      = Column(String, nullable=True)   # used when preference == "email"
    phone      = Column(String, nullable=True)   # used when preference == "sms" | "whatsapp"
    preference = Column(String, default="email") # "email" | "sms" | "whatsapp" | "console"

    # Relationship: one user → many appointments (cascade delete)
    appointments = relationship("Appointment", back_populates="user", cascade="all, delete-orphan")
    # Relationship: one user → many notification logs (cascade delete)
    notification_logs = relationship("NotificationLog", back_populates="user", cascade="all, delete-orphan")


class Appointment(Base):
    __tablename__ = "appointments"

    id               = Column(Integer, primary_key=True, index=True)
    user_id          = Column(Integer, ForeignKey("users.id"), nullable=False)
    appointment_time = Column(DateTime, nullable=False)
    status           = Column(String, default="scheduled")
    reminded         = Column(Boolean, default=False)

    # Reminder tracking
    reminder_sent_time = Column(DateTime, nullable=True)
    reminder_type      = Column(String, nullable=True)  # "email"|"sms"|"whatsapp"|"console"|"failed"

    # Relationship back to user
    user = relationship("User", back_populates="appointments")
    # Relationship: one appointment → many notification logs (cascade delete)
    notification_logs = relationship("NotificationLog", back_populates="appointment", cascade="all, delete-orphan")


class NotificationLog(Base):
    __tablename__ = "notification_logs"

    id                = Column(Integer, primary_key=True, index=True)
    appointment_id    = Column(Integer, ForeignKey("appointments.id"), nullable=False)
    user_id          = Column(Integer, ForeignKey("users.id"), nullable=False)
    notification_type = Column(String, nullable=False)  # "email" | "sms" | "whatsapp" | "console"
    status           = Column(String, nullable=False)   # "success" | "failed"
    message          = Column(Text, nullable=True)      # Success message or error details
    sent_at          = Column(DateTime, nullable=False)

    # Relationships
    user = relationship("User", back_populates="notification_logs")
    appointment = relationship("Appointment", back_populates="notification_logs")
