from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, case, func

from app.models.todo_item import TodoItem
from app.models.todo_list import TodoList
from app.schemas.items import CreateItemRequest, UpdateItemRequest


def create_item(
    db: Session,
    list_id: str,
    user_id: str,
    item_data: CreateItemRequest
) -> Optional[TodoItem]:
    """
    Create a new todo item in a list.
    Verifies that the list belongs to the user and is not deleted before creating.
    
    Args:
        db: Database session
        list_id: ID of the list to add item to
        user_id: ID of the authenticated user
        item_data: Item creation data
        
    Returns:
        Created TodoItem or None if list not found/not owned by user/deleted
    """
    # Verify list exists, belongs to user, and is not deleted
    todo_list = db.query(TodoList).filter(
        and_(
            TodoList.id == list_id,
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None)
        )
    ).first()
    
    if not todo_list:
        return None
    
    # Only an omitted position means "append". An explicit 0 must be honored.
    if item_data.position is None:
        max_position = db.query(func.max(TodoItem.position)).filter(
            TodoItem.list_id == list_id,
            TodoItem.deleted_at.is_(None)
        ).scalar()
        position = (max_position or -1) + 1
    else:
        position = item_data.position
    
    # Create new item
    new_item = TodoItem(
        list_id=list_id,
        text=item_data.text,
        position=position,
        is_done=False,
        due_date=item_data.due_date
    )
    
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    
    return new_item


def get_list_items(
    db: Session,
    list_id: str,
    user_id: str,
    include_done: bool = True,
    skip: int = 0,
    limit: int = 1000,
) -> Optional[list[TodoItem]]:
    """
    Get all non-deleted items in a list.
    Verifies that the list belongs to the user and is not deleted.
    
    Args:
        db: Database session
        list_id: ID of the list
        user_id: ID of the authenticated user
        include_done: Whether to include completed items
        
    Returns:
        List of TodoItems or None if list not found/not owned by user/deleted
    """
    # Verify list exists, belongs to user, and is not deleted
    todo_list = db.query(TodoList).filter(
        and_(
            TodoList.id == list_id,
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None)
        )
    ).first()
    
    if not todo_list:
        return None
    
    # Build query - exclude deleted items
    query = db.query(TodoItem).filter(
        TodoItem.list_id == list_id,
        TodoItem.deleted_at.is_(None)
    )
    
    if not include_done:
        query = query.filter(TodoItem.is_done.is_(False))
    
    # Order by position, then by creation date
    items = (
        query.order_by(TodoItem.position, TodoItem.created_at)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return items


def get_item_by_id(
    db: Session,
    item_id: str,
    user_id: str,
    list_id: str | None = None
) -> Optional[TodoItem]:
    """
    Get a specific non-deleted item by ID.
    Verifies that the item's list belongs to the user and neither is deleted.
    When ``list_id`` is provided it is enforced in the query itself, so a
    caller can never load (and later mutate) an item from a different list.

    Args:
        db: Database session
        item_id: ID of the item
        user_id: ID of the authenticated user
        list_id: Optional parent list the item must belong to

    Returns:
        TodoItem or None if not found/not owned by user/deleted/wrong list
    """
    conditions = [
        TodoItem.id == item_id,
        TodoItem.deleted_at.is_(None),
        TodoList.user_id == user_id,
        TodoList.deleted_at.is_(None),
    ]
    if list_id is not None:
        conditions.append(TodoItem.list_id == list_id)

    item = db.query(TodoItem).join(TodoList).filter(and_(*conditions)).first()

    return item


def update_item(
    db: Session,
    list_id: str,
    item_id: str,
    user_id: str,
    update_data: UpdateItemRequest
) -> Optional[TodoItem]:
    """
    Update an existing todo item.
    Verifies that the item belongs to ``list_id`` and that the list belongs
    to the user, so no row from another list can be updated.
    """
    item = get_item_by_id(db, item_id, user_id, list_id=list_id)

    if not item:
        return None
    
    # Update fields if provided
    if update_data.text is not None:
        item.text = update_data.text
    
    if update_data.is_done is not None:
        item.is_done = update_data.is_done
    
    if update_data.position is not None:
        item.position = update_data.position
    
    # Update due_date - allow explicit None to clear the due date
    if hasattr(update_data, 'due_date'):
        item.due_date = update_data.due_date
    
    db.commit()
    db.refresh(item)
    
    return item


def toggle_item(
    db: Session,
    list_id: str,
    item_id: str,
    user_id: str,
    is_done: bool
) -> Optional[TodoItem]:
    """
    Toggle an item's completion status.
    Verifies that the item belongs to ``list_id`` and that the list belongs
    to the user, so no row from another list can be updated.
    """
    item = get_item_by_id(db, item_id, user_id, list_id=list_id)

    if not item:
        return None
    
    item.is_done = is_done
    
    db.commit()
    db.refresh(item)
    
    return item


def reorder_items(
    db: Session,
    list_id: str,
    user_id: str,
    item_ids: list[str]
) -> Optional[list[TodoItem]]:
    """
    Reorder non-deleted items in a list by updating their positions.
    Verifies that the list belongs to the user and all items are in the list and not deleted.
    
    Args:
        db: Database session
        list_id: ID of the list
        user_id: ID of the authenticated user
        item_ids: Ordered list of item IDs (new order)
        
    Returns:
        List of reordered TodoItems or None if validation fails
    """
    # Verify list exists, belongs to user, and is not deleted
    todo_list = db.query(TodoList).filter(
        and_(
            TodoList.id == list_id,
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None)
        )
    ).first()
    
    if not todo_list:
        return None
    
    # Get all non-deleted items in the list
    items = db.query(TodoItem).filter(
        TodoItem.list_id == list_id,
        TodoItem.deleted_at.is_(None)
    ).all()
    item_dict = {item.id: item for item in items}
    
    # A reorder must cover the complete set of live items. Accepting a
    # partial order would leave omitted items with stale positions and
    # create duplicate/overlapping positions.
    if len(item_ids) != len(item_dict) or not all(
        item_id in item_dict for item_id in item_ids
    ):
        return None
    
    # Update positions
    for position, item_id in enumerate(item_ids):
        item_dict[item_id].position = position
    
    db.commit()
    
    # Return items in new order
    return [item_dict[item_id] for item_id in item_ids]


def delete_item(
    db: Session,
    list_id: str,
    item_id: str,
    user_id: str
) -> bool:
    """
    Soft delete a todo item.
    Verifies that the item belongs to ``list_id`` and that the list belongs
    to the user. A single query both authorizes and fetches the row.
    """
    item = get_item_by_id(db, item_id, user_id, list_id=list_id)

    if not item:
        return False

    # Soft delete the item
    item.deleted_at = datetime.now(timezone.utc)
    db.commit()

    return True


def count_items(
    db: Session,
    list_id: str,
    user_id: str
) -> dict:
    """
    Count total, done, and pending non-deleted items in a list in a single
    aggregate query. Ownership is part of the query via the parent list, so
    a list the user does not own simply yields zero counts (no data leaked).
    Callers still verify list access through the item/list fetch.
    """
    total, done = db.query(
        func.count(TodoItem.id),
        func.coalesce(
            func.sum(case((TodoItem.is_done.is_(True), 1), else_=0)), 0
        ),
    ).filter(
        TodoItem.list_id == list_id,
        TodoItem.deleted_at.is_(None),
        TodoItem.todo_list.has(
            and_(
                TodoList.user_id == user_id,
                TodoList.deleted_at.is_(None),
            )
        ),
    ).one()

    total = total or 0
    done = done or 0
    return {
        "total": total,
        "done": done,
        "pending": total - done,
    }
