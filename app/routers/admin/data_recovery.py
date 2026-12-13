"""
Admin Data Recovery Router

Endpoints for recovering soft-deleted data:
- View deleted users, lists, items
- Restore soft-deleted data
- Permanently delete data
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.data_recovery_service import DataRecoveryService
from app.schemas.admin import (
    DeletedUsersResponse,
    DeletedListsResponse,
    DeletedItemsResponse,
    DeletedUserResponse,
    DeletedListResponse,
    DeletedItemResponse,
    RestoreResponse,
    PermanentDeleteResponse,
)
from app.core.permissions import require_permission
from app.core.roles import Permission

router = APIRouter(prefix="/api/admin/recovery", tags=["admin-recovery"])


# ========== View Deleted Data ==========

@router.get("/users", response_model=DeletedUsersResponse)
def list_deleted_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    List all soft-deleted users.
    
    **Required Permission:** `data:restore`
    """
    users, total = DataRecoveryService.list_deleted_users(db, skip=skip, limit=limit)
    
    return DeletedUsersResponse(
        users=[DeletedUserResponse.model_validate(u) for u in users],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/lists", response_model=DeletedListsResponse)
def list_deleted_lists(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    List all soft-deleted todo lists.
    
    **Required Permission:** `data:restore`
    """
    lists, total = DataRecoveryService.list_deleted_lists(db, skip=skip, limit=limit)
    
    return DeletedListsResponse(
        lists=[DeletedListResponse.model_validate(lst) for lst in lists],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/items", response_model=DeletedItemsResponse)
def list_deleted_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    List all soft-deleted todo items.
    
    **Required Permission:** `data:restore`
    """
    items, total = DataRecoveryService.list_deleted_items(db, skip=skip, limit=limit)
    
    return DeletedItemsResponse(
        items=[DeletedItemResponse.model_validate(item) for item in items],
        total=total,
        skip=skip,
        limit=limit
    )


# ========== Restore Data ==========

@router.post("/users/{user_id}/restore", response_model=RestoreResponse)
def restore_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    Restore a soft-deleted user.
    
    **Required Permission:** `data:restore`
    """
    user = DataRecoveryService.restore_user(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted user not found: {user_id}"
        )
    
    return RestoreResponse(
        success=True,
        message=f"User {user.email} has been restored",
        resource_type="user",
        resource_id=user_id
    )


@router.post("/lists/{list_id}/restore", response_model=RestoreResponse)
def restore_list(
    list_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    Restore a soft-deleted todo list.
    
    **Required Permission:** `data:restore`
    """
    todo_list = DataRecoveryService.restore_list(db, list_id)
    
    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted list not found: {list_id}"
        )
    
    return RestoreResponse(
        success=True,
        message=f"List '{todo_list.name}' has been restored",
        resource_type="list",
        resource_id=list_id
    )


@router.post("/items/{item_id}/restore", response_model=RestoreResponse)
def restore_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_RESTORE)),
):
    """
    Restore a soft-deleted todo item.
    
    **Required Permission:** `data:restore`
    """
    item = DataRecoveryService.restore_item(db, item_id)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted item not found: {item_id}"
        )
    
    return RestoreResponse(
        success=True,
        message=f"Item '{item.text}' has been restored",
        resource_type="item",
        resource_id=item_id
    )


# ========== Permanent Delete ==========

@router.delete("/users/{user_id}/permanent", response_model=PermanentDeleteResponse)
def permanent_delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_PURGE)),
):
    """
    Permanently delete a user (hard delete).
    
    **Required Permission:** `data:purge`
    
    **Warning:** This action cannot be undone!
    """
    success = DataRecoveryService.permanent_delete_user(db, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted user not found: {user_id}"
        )
    
    return PermanentDeleteResponse(
        success=True,
        message=f"User {user_id} has been permanently deleted",
        resource_type="user",
        resource_id=user_id
    )


@router.delete("/lists/{list_id}/permanent", response_model=PermanentDeleteResponse)
def permanent_delete_list(
    list_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_PURGE)),
):
    """
    Permanently delete a todo list (hard delete).
    
    **Required Permission:** `data:purge`
    
    **Warning:** This action cannot be undone!
    """
    success = DataRecoveryService.permanent_delete_list(db, list_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted list not found: {list_id}"
        )
    
    return PermanentDeleteResponse(
        success=True,
        message=f"List {list_id} has been permanently deleted",
        resource_type="list",
        resource_id=list_id
    )


@router.delete("/items/{item_id}/permanent", response_model=PermanentDeleteResponse)
def permanent_delete_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.DATA_PURGE)),
):
    """
    Permanently delete a todo item (hard delete).
    
    **Required Permission:** `data:purge`
    
    **Warning:** This action cannot be undone!
    """
    success = DataRecoveryService.permanent_delete_item(db, item_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deleted item not found: {item_id}"
        )
    
    return PermanentDeleteResponse(
        success=True,
        message=f"Item {item_id} has been permanently deleted",
        resource_type="item",
        resource_id=item_id
    )
