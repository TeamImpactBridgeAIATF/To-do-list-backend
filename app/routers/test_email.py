"""
Test email endpoint - for debugging only
Remove this in production!
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from app.services.email_service import send_verification_email
from app.core.config import settings

router = APIRouter(prefix="/test", tags=["test"])


class TestEmailRequest(BaseModel):
    email: EmailStr


@router.post("/send-test-email")
async def send_test_email(request: TestEmailRequest):
    """
    Send a test verification email.
    For debugging SMTP issues only - REMOVE IN PRODUCTION!
    """
    try:
        # Send a test email
        send_verification_email(
            to=request.email,
            username="Test User",
            token="test-token-12345"
        )
        
        return {
            "status": "success",
            "message": f"Test email sent to {request.email}",
            "smtp_config": {
                "host": settings.SMTP_HOST,
                "port": settings.SMTP_PORT,
                "user": settings.SMTP_USER,
                "from": settings.SMTP_FROM
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send email: {str(e)}"
        )


@router.get("/email-config")
async def check_email_config():
    """Check current email configuration"""
    return {
        "smtp_host": settings.SMTP_HOST,
        "smtp_port": settings.SMTP_PORT,
        "smtp_user": settings.SMTP_USER,
        "smtp_configured": bool(settings.SMTP_USER),
        "frontend_url": settings.FRONTEND_URL
    }
