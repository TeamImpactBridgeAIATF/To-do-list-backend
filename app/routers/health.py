from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.db.session import get_db
from app.core.config import settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    """Basic health check endpoint."""
    return {"status": "healthy"}


@router.get("/health/db")
def health_check_db(db: Session = Depends(get_db)):
    """Database connectivity check."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        # Don't expose connection strings / DB internals to unauthenticated callers.
        raise HTTPException(status_code=503, detail="Database connection failed")


@router.get("/health/email")
def health_check_email():
    """Check email configuration - for debugging only."""
    return {
        "status": "configured" if settings.SMTP_USER else "not_configured",
        "smtp_host": settings.SMTP_HOST,
        "smtp_port": settings.SMTP_PORT,
        "smtp_user": settings.SMTP_USER,
        "smtp_from": settings.SMTP_FROM,
        "frontend_url": settings.FRONTEND_URL,
        "smtp_configured": bool(settings.SMTP_USER),
    }


class TestEmailRequest(BaseModel):
    email: EmailStr


@router.post("/health/send-test-email")
async def send_test_email(request: TestEmailRequest):
    """
    Send a test verification email - for debugging SMTP issues.
    Remove or protect this endpoint in production!
    """
    from app.services.email_service import send_verification_email
    
    if not settings.SMTP_USER:
        raise HTTPException(
            status_code=503,
            detail="SMTP not configured. Set SMTP_USER and other SMTP environment variables."
        )
    
    try:
        send_verification_email(
            to=request.email,
            username="Test User",
            token="test-token-12345-not-for-real-verification"
        )
        
        return {
            "status": "success",
            "message": f"Test email sent to {request.email}",
            "note": "Check your inbox and spam folder. Also check backend logs for detailed SMTP output.",
            "smtp_config": {
                "host": settings.SMTP_HOST,
                "port": settings.SMTP_PORT,
                "user": settings.SMTP_USER,
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send email: {str(e)}"
        )
