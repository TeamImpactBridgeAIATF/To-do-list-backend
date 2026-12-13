from datetime import datetime, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.todo_list import TodoList
from app.models.todo_item import TodoItem


def create_list(db: Session, user_id: str, name: str) -> TodoList:
    """Create a new to-do list for the user."""
    new_list = TodoList(user_id=user_id, name=name)
    db.add(new_list)
    db.commit()
    db.refresh(new_list)
    return new_list


def get_user_lists(
    db: Session,
    user_id: str,
    skip: int = 0,
    limit: int = 100,
) -> list[TodoList]:
    """Get the user's non-deleted lists, newest first (paginated)."""
    return (
        db.query(TodoList)
        .filter(
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None)
        )
        .order_by(TodoList.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_list_by_id(db: Session, list_id: str, user_id: str) -> TodoList | None:
    """
    Get a specific non-deleted list by ID.
    Returns None if list doesn't exist, is deleted, or doesn't belong to the user.
    This enforces user data isolation.
    """
    return (
        db.query(TodoList)
        .filter(
            TodoList.id == list_id,
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None)
        )
        .first()
    )


def update_list_name(db: Session, list_id: str, user_id: str, new_name: str) -> TodoList | None:
    """
    Update the name of a list.
    Returns None if list doesn't exist, is deleted, or doesn't belong to the user.
    """
    todo_list = get_list_by_id(db, list_id, user_id)
    if not todo_list:
        return None
    
    todo_list.name = new_name
    db.commit()
    db.refresh(todo_list)
    return todo_list


def delete_list(db: Session, list_id: str, user_id: str) -> bool:
    """
    Soft delete a list (and cascade soft delete to all its items).
    Returns True if deleted, False if list doesn't exist or doesn't belong to user.
    """
    todo_list = get_list_by_id(db, list_id, user_id)
    if not todo_list:
        return False
    
    now = datetime.now(timezone.utc)
    # Soft delete the list
    todo_list.deleted_at = now

    # Cascade soft delete to all items in this list
    db.query(TodoItem).filter(
        TodoItem.list_id == list_id,
        TodoItem.deleted_at.is_(None)
    ).update({"deleted_at": now}, synchronize_session=False)
    
    db.commit()
    return True


def get_open_item_counts(db: Session, user_id: str) -> dict[str, int]:
    """
    Return {list_id: open_item_count} for all of a user's non-deleted lists
    in a single GROUP BY query, avoiding an N+1 per-list COUNT.
    """
    rows = (
        db.query(TodoItem.list_id, func.count(TodoItem.id))
        .join(TodoList, TodoItem.list_id == TodoList.id)
        .filter(
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None),
            TodoItem.deleted_at.is_(None),
            TodoItem.is_done.is_(False),
        )
        .group_by(TodoItem.list_id)
        .all()
    )
    return {list_id: count for list_id, count in rows}
