from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.items import (
    CreateItemRequest,
    UpdateItemRequest,
    ToggleItemRequest,
    ReorderItemsRequest,
    ItemResponse,
    ItemListResponse,
    DeleteItemResponse
)
from app.services import item_service

router = APIRouter(prefix="/api/lists/{list_id}/items", tags=["items"])


@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new todo item"
)
def create_item(
    list_id: str,
    item_data: CreateItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new todo item in a specific list.
    
    - **list_id**: UUID of the todo list
    - **text**: Item content (1-1000 characters)
    - **position**: Optional position in list (defaults to end)
    
    Returns the created item.
    """
    item = item_service.create_item(db, list_id, current_user.id, item_data)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found or access denied"
        )
    
    return item


@router.get(
    "",
    response_model=ItemListResponse,
    summary="Get all items in a list"
)
def get_list_items(
    list_id: str,
    include_done: bool = True,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all items in a specific list.
    
    - **list_id**: UUID of the todo list
    - **include_done**: Whether to include completed items (default: true)
    
    Returns all items with summary counts.
    """
    items = item_service.get_list_items(
        db, list_id, current_user.id, include_done, skip=skip, limit=limit
    )

    if items is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found or access denied"
        )

    # Counts cover every live item, not just the current page. A single
    # aggregate query replaces the old duplicate ownership SELECT + 2 COUNTs.
    counts = item_service.count_items(db, list_id, current_user.id)

    return ItemListResponse(
        items=items,
        total_count=counts["total"],
        done_count=counts["done"],
        pending_count=counts["pending"]
    )


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Get a specific item"
)
def get_item(
    list_id: str,
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a specific todo item by ID.
    
    - **list_id**: UUID of the todo list
    - **item_id**: UUID of the todo item
    
    Returns the item details.
    """
    item = item_service.get_item_by_id(db, item_id, current_user.id, list_id=list_id)

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found or access denied"
        )
    
    return item


@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Update a todo item"
)
def update_item(
    list_id: str,
    item_id: str,
    update_data: UpdateItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update an existing todo item.
    
    - **list_id**: UUID of the todo list
    - **item_id**: UUID of the todo item
    - **text**: Optional updated text
    - **is_done**: Optional completion status
    - **position**: Optional new position
    
    Returns the updated item.
    """
    item = item_service.update_item(db, list_id, item_id, current_user.id, update_data)

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found or access denied"
        )
    
    return item


@router.patch(
    "/{item_id}/toggle",
    response_model=ItemResponse,
    summary="Toggle item completion status"
)
def toggle_item(
    list_id: str,
    item_id: str,
    toggle_data: ToggleItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Toggle an item's completion status (convenience endpoint).
    
    - **list_id**: UUID of the todo list
    - **item_id**: UUID of the todo item
    - **is_done**: New completion status
    
    Returns the updated item.
    """
    item = item_service.toggle_item(db, list_id, item_id, current_user.id, toggle_data.is_done)

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found or access denied"
        )
    
    return item


@router.post(
    "/reorder",
    response_model=ItemListResponse,
    summary="Reorder items in a list"
)
def reorder_items(
    list_id: str,
    reorder_data: ReorderItemsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Reorder all items in a list.
    
    - **list_id**: UUID of the todo list
    - **item_ids**: Ordered list of item UUIDs (new order)
    
    Returns all items in the new order with counts.
    """
    items = item_service.reorder_items(
        db, list_id, current_user.id, reorder_data.item_ids
    )
    
    if items is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found, invalid items, or access denied"
        )
    
    # Calculate counts
    counts = item_service.count_items(db, list_id, current_user.id)
    
    return ItemListResponse(
        items=items,
        total_count=counts["total"],
        done_count=counts["done"],
        pending_count=counts["pending"]
    )


@router.delete(
    "/{item_id}",
    response_model=DeleteItemResponse,
    summary="Delete a todo item"
)
def delete_item(
    list_id: str,
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a todo item permanently.
    
    - **list_id**: UUID of the todo list
    - **item_id**: UUID of the todo item
    
    Returns confirmation message.
    """
    # Ownership and parent-list membership are checked inside the service's
    # single query, so no separate pre-fetch is needed.
    success = item_service.delete_item(db, list_id, item_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found or access denied"
        )
    
    return DeleteItemResponse(
        message="Item deleted successfully",
        deleted_item_id=item_id
    )
