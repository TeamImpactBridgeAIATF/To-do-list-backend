import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.models.user import User
from app.models.token import PasswordResetToken, EmailVerificationToken
from app.core.config import settings


# Verify against a real bcrypt hash even when the email is unknown, so login
# timing does not reveal whether an account exists (user enumeration).
_DUMMY_HASH = hash_password("dummy-password-for-timing-equalization")


def get_user_by_email(db: Session, email: str, include_deleted: bool = False) -> User | None:
    """
    Get user by email.
    
    Args:
        db: Database session
        email: User email
        include_deleted: If True, includes soft-deleted users
        
    Returns:
        User or None
    """
    # Email addresses are case-insensitive in practice. Normalize both sides
    # so a differently-cased or autofilled address still finds the account.
    normalized = email.strip().lower()
    query = db.query(User).filter(func.lower(User.email) == normalized)
    if not include_deleted:
        query = query.filter(User.deleted_at.is_(None))
    return query.first()


def get_user_by_id(db: Session, user_id: str) -> User | None:
    """Get user by ID, excluding soft-deleted users"""
    return db.query(User).filter(
        User.id == user_id,
        User.deleted_at.is_(None)
    ).first()


def create_user(
    db: Session, 
    name: str, 
    email: str, 
    password: str,
    role: str = "user"
) -> tuple[User, str]:
    """
    Create a new user and issue a verification token.
    
    Args:
        db: Database session
        name: User's full name
        email: User's email address
        password: Plain text password (will be hashed)
        role: User role (default: "user")
        
    Returns:
        Tuple of (user, verification_token)
        Caller is responsible for sending the verification email
        (use BackgroundTasks so the response is not delayed by the email call).
    """
    from app.core.roles import Role
    
    # Validate role - default to "user" if invalid
    try:
        Role(role)
    except ValueError:
        role = "user"
    
    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        status="active",
        role=role
    )
    db.add(user)
    db.flush()
    
    # Generate verification token
    token = secrets.token_urlsafe(32)
    evt = EmailVerificationToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.now(timezone.utc)
        + timedelta(hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS),
    )
    db.add(evt)
    db.commit()
    db.refresh(user)
    return user, token


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    password_hash = user.password_hash if user and user.password_hash else _DUMMY_HASH
    valid = verify_password(password, password_hash)
    if not user or not user.password_hash or not valid:
        return None
    return user


def verify_email(db: Session, token: str) -> User | None:
    """
    Consume a verification token and mark the user's email as verified.
    Returns the user on success, None if the token is invalid or expired.
    """
    evt = (
        db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.token == token)
        .first()
    )
    if not evt:
        return None
    if evt.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        return None

    user = get_user_by_id(db, evt.user_id)
    if not user:
        return None

    user.email_verified = datetime.now(timezone.utc)
    db.delete(evt)
    db.commit()
    db.refresh(user)
    return user


def resend_verification_email(db: Session, email: str) -> tuple[str | None, str | None, str | None]:
    """
    Delete existing tokens and issue a fresh verification token.
    Returns (email, name, token) so the caller can send email via BackgroundTasks.
    Returns (None, None, None) if the email doesn't exist or is already verified
    (caller should not reveal this distinction to the client).
    """
    user = get_user_by_email(db, email)
    if not user or user.email_verified is not None:
        return None, None, None

    db.query(EmailVerificationToken).filter(
        EmailVerificationToken.user_id == user.id
    ).delete()
    db.flush()

    new_token = secrets.token_urlsafe(32)
    evt = EmailVerificationToken(
        user_id=user.id,
        token=new_token,
        expires_at=datetime.now(timezone.utc)
        + timedelta(hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS),
    )
    db.add(evt)
    db.commit()
    return user.email, user.name, new_token


def issue_tokens(user: User) -> dict:
    payload = {
        "user_id": user.id,
        "email": user.email,
        "status": user.status,
    }
    return {
        "access_token": create_access_token(payload),
        "refresh_token": create_refresh_token(payload),
    }


def create_password_reset(db: Session, email: str) -> tuple[str | None, str | None, str | None]:
    """
    Invalidate old reset tokens and issue a fresh one.
    Returns (email, name, token) so the caller can send email via BackgroundTasks.
    Returns (None, None, None) if the email doesn't exist (caller should NOT reveal this).
    """
    user = get_user_by_email(db, email)
    if not user:
        return None, None, None

    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id
    ).delete()

    token = secrets.token_urlsafe(32)
    # Store only a digest so a database leak cannot be used to reset passwords.
    token_digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    prt = PasswordResetToken(
        user_id=user.id,
        token=token_digest,
        expires_at=datetime.now(timezone.utc)
        + timedelta(hours=settings.PASSWORD_RESET_EXPIRE_HOURS),
    )
    db.add(prt)
    db.commit()
    return user.email, user.name, token


def reset_password(db: Session, token: str, new_password: str) -> User | None:
    token_digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    prt = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.token == token_digest,
            PasswordResetToken.used_at.is_(None),
        )
        .first()
    )
    if not prt or prt.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        return None

    user = get_user_by_id(db, prt.user_id)
    if not user:
        return None

    user.password_hash = hash_password(new_password)
    user.password_changed_at = datetime.now(timezone.utc).replace(microsecond=0)
    prt.used_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, current_password: str, new_password: str) -> bool:
    """
    Change password for an authenticated user who knows their current password.
    Also stamps password_changed_at so all existing sessions become invalid.
    Returns True on success, False if current_password is wrong.
    """
    if not user.password_hash:
        return False
    if not verify_password(current_password, user.password_hash):
        return False
    user.password_hash = hash_password(new_password)
    user.password_changed_at = datetime.now(timezone.utc).replace(microsecond=0)
    db.commit()
    return True
