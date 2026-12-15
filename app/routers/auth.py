from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Cookie, Depends, HTTPException, Request, Response, status
from jose import JWTError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_active_user, get_current_user
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    ResendVerificationRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)
from app.services import auth_service
from app.services.email_service import (
    send_verification_email,
    send_password_reset_email,
)
from app.core.config import settings
from app.core.limiter import limiter
from app.core.security import (
    decode_refresh_token,
    decode_token,
    token_issued_before_password_change,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

COOKIE_OPTS = dict(
    httponly=True,
    secure=settings.ENVIRONMENT != "development",
    # Use "none" for cross-domain cookies in production, "lax" for local development
    samesite="none" if settings.ENVIRONMENT == "production" else "lax",
    max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
)


@router.post("/register", response_model=MessageResponse, status_code=201)
@limiter.limit("5/minute")
def register(
    request: Request,
    body: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    # A single lookup (including soft-deleted rows) is enough. A soft-deleted
    # account must NOT be reactivatable by an attacker who registers the same
    # email — that would hand over the old account without verification.
    existing = auth_service.get_user_by_email(db, body.email, include_deleted=True)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    try:
        user, token = auth_service.create_user(db, body.name, body.email, body.password)
        # Email sent after 201 is returned — user does not wait for SMTP/API round-trip
        background_tasks.add_task(send_verification_email, user.email, user.name, token)
    except IntegrityError:
        # Concurrent registration of the same email: the unique index wins.
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    return {"message": "Registration successful. Please check your email to verify your account."}


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(request: Request, body: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, body.email, body.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.status == "banned":
        raise HTTPException(status_code=403, detail="Account suspended")
    if user.email_verified is None:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email address before logging in. Check your inbox for the verification link.",
        )

    tokens = auth_service.issue_tokens(user)
    response.set_cookie(key="access_token", value=tokens["access_token"], **COOKIE_OPTS)
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="none" if settings.ENVIRONMENT == "production" else "lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    # The access token is delivered only via the HttpOnly cookie. Returning it
    # in the JSON body would let scripts persist it and defeat XSS protection.
    return TokenResponse(
        user_id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        email_verified=user.email_verified is not None,
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    access_token: str | None = Cookie(default=None),
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    """
    Clear auth cookies and revoke all existing sessions for the user.

    Tokens are stateless, so revocation is implemented by stamping
    ``password_changed_at``: both get_current_user and /refresh reject any
    token issued before that moment. This deliberately signs the account out
    everywhere, so a copied refresh token cannot stay valid for the rest of
    its 7-day window.
    """
    # Identify the user from either cookie, so logout still revokes when the
    # access token has already expired but the refresh token is alive.
    user = None
    for token, decoder in (
        (access_token, decode_token),
        (refresh_token, decode_refresh_token),
    ):
        if not token:
            continue
        try:
            user_id = decoder(token).get("user_id")
        except JWTError:
            continue
        if user_id:
            user = auth_service.get_user_by_id(db, user_id)
            if user:
                break

    if user:
        user.password_changed_at = datetime.now(timezone.utc).replace(microsecond=0)
        db.commit()

    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        status=current_user.status,
        role=current_user.role,
        email_verified=current_user.email_verified is not None,
    )


@router.post("/refresh", response_model=MessageResponse)
def refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    """
    Silently renew the access token using the HttpOnly refresh token cookie.
    Also rotates the refresh token (sliding window) to keep active sessions alive.

    Returns 401 if the refresh token is missing, expired, or invalid.
    The frontend interceptor calls this automatically on any 401 response
    and retries the original request once — users never see a login screen
    unless the refresh token itself has expired.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Session expired. Please sign in again.",
    )
    if not refresh_token:
        raise credentials_exception

    try:
        payload = decode_refresh_token(refresh_token)
        user_id: str = payload.get("user_id")
        if not user_id:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = auth_service.get_user_by_id(db, user_id)
    if not user:
        raise credentials_exception
    # A refresh token issued before a password change or logout must not be
    # able to mint a fresh access token with a new iat.
    if token_issued_before_password_change(payload, user.password_changed_at):
        raise credentials_exception
    if user.status == "banned":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account suspended")

    # Issue a fresh access token + rotated refresh token
    tokens = auth_service.issue_tokens(user)
    response.set_cookie(key="access_token", value=tokens["access_token"], **COOKIE_OPTS)
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="none" if settings.ENVIRONMENT == "production" else "lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )
    return {"message": "Token refreshed"}


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Change password for an authenticated user who knows their current password.
    Requires a valid session (access token cookie).
    """
    success = auth_service.change_password(
        db, current_user, body.current_password, body.new_password
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    return {"message": "Password changed successfully"}


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(body: VerifyEmailRequest, db: Session = Depends(get_db)):
    """Verify email address using the token sent via email."""
    user = auth_service.verify_email(db, body.token)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
    return {"message": "Email verified successfully. You can now log in."}


@router.post("/resend-verification", response_model=MessageResponse)
@limiter.limit("3/minute")
def resend_verification(
    request: Request,
    body: ResendVerificationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Resend verification email. Always returns 200 regardless of outcome
    to prevent email enumeration.
    """
    email, name, token = auth_service.resend_verification_email(db, body.email)
    if token:
        background_tasks.add_task(send_verification_email, email, name, token)
    return {"message": "If that email is registered and unverified, a new verification link has been sent."}


@router.post("/forgot-password", response_model=MessageResponse)
@limiter.limit("3/minute")
def forgot_password(
    request: Request,
    body: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Request password reset. Always returns 200 regardless of outcome
    to prevent email enumeration.
    """
    email, name, token = auth_service.create_password_reset(db, body.email)
    if token:
        background_tasks.add_task(send_password_reset_email, email, name, token)
    return {"message": "If that email is registered, a password reset link has been sent."}


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset password using the token sent via email."""
    user = auth_service.reset_password(db, body.token, body.new_password)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    return {"message": "Password reset successfully. You can now log in with your new password."}
