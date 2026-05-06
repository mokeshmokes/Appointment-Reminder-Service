from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from logger import get_logger
import models
import schemas

router = APIRouter(prefix="/users", tags=["Users"])
logger = get_logger(__name__)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
)
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Create a user.
    - preference='email'    → email is required
    - preference='sms'      → phone is required (E.164 format)
    - preference='whatsapp' → phone is required (E.164 format)
    """
    try:
        # Enforce preference-specific contact requirement
        try:
            data.validate_contact()
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                                detail=str(exc))

        # Duplicate check — email OR phone must be unique
        if data.email:
            existing = db.query(models.User).filter(
                models.User.email == data.email
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"A user with email '{data.email}' already exists.",
                )
        if data.phone:
            existing = db.query(models.User).filter(
                models.User.phone == data.phone
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"A user with phone '{data.phone}' already exists.",
                )

        user = models.User(**data.dict())
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info("User created — id=%s name='%s' preference=%s",
                    user.id, user.name, user.preference)
        return user

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to create user: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.get(
    "/",
    response_model=list[schemas.UserResponse],
    summary="List all users",
)
def get_users(db: Session = Depends(get_db)):
    """Return all users."""
    try:
        users = db.query(models.User).all()
        logger.debug("Fetched %s users.", len(users))
        return users
    except Exception as exc:
        logger.error("Failed to fetch users: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.get(
    "/{user_id}",
    response_model=schemas.UserResponse,
    summary="Get a user by ID",
)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Return a single user by their ID."""
    try:
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found.",
            )
        return user
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to fetch user id=%s: %s", user_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.patch(
    "/{user_id}",
    response_model=schemas.UserResponse,
    summary="Update a user",
)
def update_user(user_id: int, data: schemas.UserUpdate,
                db: Session = Depends(get_db)):
    """Partially update a user's name, email, phone, or preference."""
    try:
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found.",
            )

        update_data = data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)
        logger.info("User id=%s updated: %s", user_id, update_data)
        return user

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to update user id=%s: %s", user_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a user",
)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user and all their appointments and notification logs."""
    try:
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found.",
            )

        # Count related records for logging
        appointment_count = db.query(models.Appointment).filter(
            models.Appointment.user_id == user_id
        ).count()
        
        notification_count = db.query(models.NotificationLog).filter(
            models.NotificationLog.user_id == user_id
        ).count()

        # Delete user (cascade will handle appointments and notification logs)
        db.delete(user)
        db.commit()
        
        logger.info(
            "User id=%s deleted successfully. Cascade deleted: %d appointments, %d notification logs.",
            user_id, appointment_count, notification_count
        )
        
        return {
            "message": f"User {user_id} deleted successfully.",
            "deleted_appointments": appointment_count,
            "deleted_notification_logs": notification_count
        }

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Failed to delete user id=%s: %s", user_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        )
