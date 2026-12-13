from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.lists import (
    CreateListRequest,
    DeleteListResponse,
    ListDetailResponse,
    ListResponse,
    UpdateListRequest,
)
from app.services import item_service, list_service

router = APIRouter(prefix="/api/lists", tags=["lists"])


@router.post("", response_model=ListResponse, status_code=status.HTTP_201_CREATED)
def create_list(
    body: CreateListRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Create a new to-do list."""
    new_list = list_service.create_list(db, current_user.id, body.name)
    
    return ListResponse(
        id=new_list.id,
        name=new_list.name,
        open_items_count=0,  # New list has no items
        created_at=new_list.created_at,
        updated_at=new_list.updated_at,
    )


@router.get("", response_model=list[ListResponse])
def get_all_lists(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get the current user's lists, paginated."""
    user_lists = list_service.get_user_lists(db, current_user.id, skip=skip, limit=limit)
    open_counts = list_service.get_open_item_counts(db, current_user.id)

    return [
        ListResponse(
            id=todo_list.id,
            name=todo_list.name,
            open_items_count=open_counts.get(todo_list.id, 0),
            created_at=todo_list.created_at,
            updated_at=todo_list.updated_at,
        )
        for todo_list in user_lists
    ]


@router.get("/{list_id}", response_model=ListDetailResponse)
def get_list(
    list_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get a specific list with its details."""
    todo_list = list_service.get_list_by_id(db, list_id, current_user.id)
    
    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found or you don't have permission to access it",
        )
    
    return ListDetailResponse(
        id=todo_list.id,
        name=todo_list.name,
        open_items_count=list_service.get_open_item_counts(db, current_user.id).get(list_id, 0),
        created_at=todo_list.created_at,
        updated_at=todo_list.updated_at,
        items=item_service.get_list_items(db, list_id, current_user.id) or [],
    )


@router.put("/{list_id}", response_model=ListResponse)
def update_list(
    list_id: str,
    body: UpdateListRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update a list's name."""
    updated_list = list_service.update_list_name(db, list_id, current_user.id, body.name)
    
    if not updated_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found or you don't have permission to update it",
        )
    
    return ListResponse(
        id=updated_list.id,
        name=updated_list.name,
        open_items_count=list_service.get_open_item_counts(db, current_user.id).get(list_id, 0),
        created_at=updated_list.created_at,
        updated_at=updated_list.updated_at,
    )


@router.delete("/{list_id}", response_model=DeleteListResponse)
def delete_list(
    list_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete a list and all its items."""
    success = list_service.delete_list(db, list_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found or you don't have permission to delete it",
        )
    
    return DeleteListResponse(
        message="List deleted successfully",
        deleted_list_id=list_id,
    )
