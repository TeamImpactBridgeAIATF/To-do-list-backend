"""
Admin User Management Router

Endpoints for managing users:
- List users with filtering
- View user details
- Update user roles
- Ban/unban users
- Delete users (soft delete)
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.admin_service import AdminService
from app.schemas.admin import (
    UserAdminResponse,
    UserListResponse,
    RoleUpdateRequest,
    UserBanRequest,
    UserActionResponse,
)
from app.core.permissions import require_permission
from app.core.roles import Permission

router = APIRouter(prefix="/api/admin/users", tags=["admin-users"])


@router.get("", response_model=UserListResponse)
def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Max records to return"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    role: Optional[str] = Query(None, description="Filter by role"),
    include_deleted: bool = Query(False, description="Include soft-deleted users"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_READ)),
):
    """
    List all users with optional filtering and pagination.
    
    **Required Permission:** `user:read`
    
    **Query Parameters:**
    - skip: Pagination offset
    - limit: Max results per page
    - search: Search term for name/email
    - role: Filter by role (user, moderator, admin, super_admin)
    - include_deleted: Include soft-deleted users
    """
    users, total = AdminService.list_users(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        role_filter=role,
        include_deleted=include_deleted
    )
    
    return UserListResponse(
        users=[UserAdminResponse.model_validate(u) for u in users],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{user_id}", response_model=UserAdminResponse)
def get_user(
    user_id: str,
    include_deleted: bool = Query(False, description="Include soft-deleted users"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_READ)),
):
    """
    Get detailed information about a specific user.
    
    **Required Permission:** `user:read`
    """
    user = AdminService.get_user_by_id(db, user_id, include_deleted=include_deleted)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    return UserAdminResponse.model_validate(user)


@router.put("/{user_id}/role", response_model=UserAdminResponse)
def update_user_role(
    user_id: str,
    body: RoleUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.ROLE_ASSIGN)),
):
    """
    Update a user's role.
    
    **Required Permission:** `role:assign`
    
    **Role Assignment Rules:**
    - Super admins can assign any role
    - Admins can assign: user, moderator (not admin or super_admin)
    - Moderators and users cannot assign roles
    
    **Request Body:**
    ```json
    {
        "role": "admin"
    }
    ```
    """
    # Prevent users from changing their own role
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )
    
    try:
        user = AdminService.update_user_role(
            db=db,
            user_id=user_id,
            new_role=body.role,
            admin_role=current_user.role
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    return UserAdminResponse.model_validate(user)


@router.post("/{user_id}/ban", response_model=UserActionResponse)
def ban_user(
    user_id: str,
    body: UserBanRequest = UserBanRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_BAN)),
):
    """
    Ban a user (set status to 'banned').
    
    **Required Permission:** `user:ban`
    
    **Request Body (optional):**
    ```json
    {
        "reason": "Violation of terms of service"
    }
    ```
    """
    # Prevent users from banning themselves
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot ban yourself"
        )
    
    try:
        user = AdminService.ban_user(
            db, user_id, actor_role=current_user.role, reason=body.reason
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    return UserActionResponse(
        success=True,
        message=f"User {user.email} has been banned",
        user=UserAdminResponse.model_validate(user)
    )


@router.post("/{user_id}/unban", response_model=UserActionResponse)
def unban_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_BAN)),
):
    """
    Unban a user (set status back to 'active').
    
    **Required Permission:** `user:ban`
    """
    try:
        user = AdminService.unban_user(db, user_id, actor_role=current_user.role)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    return UserActionResponse(
        success=True,
        message=f"User {user.email} has been unbanned",
        user=UserAdminResponse.model_validate(user)
    )


@router.delete("/{user_id}", response_model=UserActionResponse)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_DELETE)),
):
    """
    Soft delete a user.
    
    **Required Permission:** `user:delete`
    
    **Note:** This is a soft delete. The user can be restored later.
    Use the data recovery endpoints to restore or permanently delete.
    """
    # Prevent users from deleting themselves
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    try:
        user = AdminService.soft_delete_user(db, user_id, actor_role=current_user.role)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    return UserActionResponse(
        success=True,
        message=f"User {user.email} has been deleted",
        user=UserAdminResponse.model_validate(user)
    )
