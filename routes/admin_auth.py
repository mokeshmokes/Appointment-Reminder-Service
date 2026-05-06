"""
Admin authentication routes.

Simple hardcoded admin login system for protecting admin dashboard.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from logger import get_logger

router = APIRouter(prefix="/admin", tags=["Admin Auth"])
logger = get_logger(__name__)

# Hardcoded admin credentials (for simplicity)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminLoginResponse(BaseModel):
    success: bool
    message: str
    authenticated: bool


@router.post(
    "/login",
    response_model=AdminLoginResponse,
    summary="Admin login",
    description="Authenticate admin user with hardcoded credentials"
)
def admin_login(credentials: AdminLoginRequest):
    """
    Authenticate admin user.
    
    Hardcoded credentials:
    - Username: admin
    - Password: admin123
    
    Returns success flag for frontend to store in localStorage.
    """
    try:
        logger.info("Admin login attempt for username: %s", credentials.username)
        
        # Validate credentials
        if credentials.username == ADMIN_USERNAME and credentials.password == ADMIN_PASSWORD:
            logger.info("✅ Admin login successful for: %s", credentials.username)
            return AdminLoginResponse(
                success=True,
                message="Login successful",
                authenticated=True
            )
        else:
            logger.warning("❌ Admin login failed for: %s", credentials.username)
            return AdminLoginResponse(
                success=False,
                message="Invalid username or password",
                authenticated=False
            )
            
    except Exception as exc:
        logger.error("Admin login error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login error: {exc}"
        )


@router.post(
    "/logout",
    summary="Admin logout",
    description="Logout admin user (frontend handles session clearing)"
)
def admin_logout():
    """
    Admin logout endpoint.
    
    Frontend handles clearing localStorage.
    This endpoint just confirms logout action.
    """
    logger.info("Admin logout requested")
    return {
        "success": True,
        "message": "Logged out successfully"
    }


@router.get(
    "/verify",
    summary="Verify admin session",
    description="Simple endpoint to verify if admin is authenticated (frontend check)"
)
def verify_admin():
    """
    Simple verification endpoint.
    
    Frontend can call this to verify session is still valid.
    Since we're using localStorage, this just returns success.
    """
    return {
        "success": True,
        "message": "Admin verification endpoint",
        "note": "Authentication is handled client-side via localStorage"
    }