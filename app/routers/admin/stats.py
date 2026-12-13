"""
Admin Statistics Router

Endpoints for system statistics and analytics
"""

from fastapi import APIRouter, Depends
from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.todo_list import TodoList
from app.models.todo_item import TodoItem
from app.core.permissions import require_permission
from app.core.roles import Permission
from pydantic import BaseModel


class SystemStatsResponse(BaseModel):
    """System-wide statistics"""
    total_users: int
    verified_users: int
    unverified_users: int
    banned_users: int
    deleted_users: int
    total_lists: int
    total_items: int
    completed_items: int
    pending_items: int
    items_with_due_date: int
    overdue_items: int


class UserStatsResponse(BaseModel):
    """User role breakdown"""
    super_admins: int
    admins: int
    moderators: int
    users: int


router = APIRouter(prefix="/api/admin/stats", tags=["admin-stats"])


@router.get("/system", response_model=SystemStatsResponse)
def get_system_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_READ)),
):
    """
    Get system-wide statistics.
    
    **Required Permission:** `user:read`
    """
    # User stats
    total_users = db.query(func.count(User.id)).scalar() or 0
    verified_users = db.query(func.count(User.id)).filter(
        User.email_verified.isnot(None)
    ).scalar() or 0
    unverified_users = total_users - verified_users
    banned_users = db.query(func.count(User.id)).filter(
        User.status == "banned"
    ).scalar() or 0
    deleted_users = db.query(func.count(User.id)).filter(
        User.deleted_at.isnot(None)
    ).scalar() or 0
    
    # List stats
    total_lists = db.query(func.count(TodoList.id)).filter(
        TodoList.deleted_at.is_(None)
    ).scalar() or 0
    
    # Item stats
    total_items = db.query(func.count(TodoItem.id)).filter(
        TodoItem.deleted_at.is_(None)
    ).scalar() or 0
    completed_items = db.query(func.count(TodoItem.id)).filter(
        and_(
            TodoItem.deleted_at.is_(None),
            TodoItem.is_done.is_(True)
        )
    ).scalar() or 0
    pending_items = total_items - completed_items
    
    items_with_due_date = db.query(func.count(TodoItem.id)).filter(
        and_(
            TodoItem.deleted_at.is_(None),
            TodoItem.due_date.isnot(None)
        )
    ).scalar() or 0
    
    overdue_items = db.query(func.count(TodoItem.id)).filter(
        and_(
            TodoItem.deleted_at.is_(None),
            TodoItem.is_done.is_(False),
            TodoItem.due_date.isnot(None),
            TodoItem.due_date < func.now()
        )
    ).scalar() or 0
    
    return SystemStatsResponse(
        total_users=total_users,
        verified_users=verified_users,
        unverified_users=unverified_users,
        banned_users=banned_users,
        deleted_users=deleted_users,
        total_lists=total_lists,
        total_items=total_items,
        completed_items=completed_items,
        pending_items=pending_items,
        items_with_due_date=items_with_due_date,
        overdue_items=overdue_items
    )


@router.get("/users", response_model=UserStatsResponse)
def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.USER_READ)),
):
    """
    Get user role statistics.
    
    **Required Permission:** `user:read`
    """
    super_admins = db.query(func.count(User.id)).filter(
        and_(
            User.role == "super_admin",
            User.deleted_at.is_(None)
        )
    ).scalar() or 0
    
    admins = db.query(func.count(User.id)).filter(
        and_(
            User.role == "admin",
            User.deleted_at.is_(None)
        )
    ).scalar() or 0
    
    moderators = db.query(func.count(User.id)).filter(
        and_(
            User.role == "moderator",
            User.deleted_at.is_(None)
        )
    ).scalar() or 0
    
    users = db.query(func.count(User.id)).filter(
        and_(
            User.role == "user",
            User.deleted_at.is_(None)
        )
    ).scalar() or 0
    
    return UserStatsResponse(
        super_admins=super_admins,
        admins=admins,
        moderators=moderators,
        users=users
    )
