"""
Data Recovery Service Layer

Handles recovery and permanent deletion of soft-deleted data:
- Lists
- Items
- Users
"""

from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.todo_list import TodoList
from app.models.todo_item import TodoItem
from app.models.token import PasswordResetToken


class DataRecoveryService:
    """Service for recovering soft-deleted data"""
    
    @staticmethod
    def list_deleted_users(
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[User], int]:
        """
        List all soft-deleted users.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Max number of records to return
            
        Returns:
            Tuple of (users list, total count)
        """
        query = db.query(User).filter(User.deleted_at.isnot(None))
        total = query.count()
        users = query.order_by(User.deleted_at.desc()).offset(skip).limit(limit).all()
        return users, total
    
    @staticmethod
    def list_deleted_lists(
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[TodoList], int]:
        """
        List all soft-deleted todo lists.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Max number of records to return
            
        Returns:
            Tuple of (lists, total count)
        """
        query = db.query(TodoList).filter(TodoList.deleted_at.isnot(None))
        total = query.count()
        lists = query.order_by(TodoList.deleted_at.desc()).offset(skip).limit(limit).all()
        return lists, total
    
    @staticmethod
    def list_deleted_items(
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[TodoItem], int]:
        """
        List all soft-deleted todo items.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Max number of records to return
            
        Returns:
            Tuple of (items, total count)
        """
        query = db.query(TodoItem).filter(TodoItem.deleted_at.isnot(None))
        total = query.count()
        items = query.order_by(TodoItem.deleted_at.desc()).offset(skip).limit(limit).all()
        return items, total
    
    @staticmethod
    def restore_user(db: Session, user_id: str) -> Optional[User]:
        """
        Restore a soft-deleted user.
        
        Args:
            db: Database session
            user_id: User UUID
            
        Returns:
            Restored user or None if not found
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.isnot(None)
        ).first()
        
        if not user:
            return None

        # soft_delete_user cascades the soft delete to the user's lists and
        # items; restore those same rows so the account is usable again.
        deleted_at = user.deleted_at
        now = datetime.now(timezone.utc)
        list_ids = db.query(TodoList.id).filter(TodoList.user_id == user_id)
        db.query(TodoItem).filter(
            TodoItem.list_id.in_(list_ids),
            TodoItem.deleted_at.isnot(None),
            TodoItem.deleted_at >= deleted_at,
        ).update({"deleted_at": None}, synchronize_session=False)
        db.query(TodoList).filter(
            TodoList.user_id == user_id,
            TodoList.deleted_at.isnot(None),
            TodoList.deleted_at >= deleted_at,
        ).update({"deleted_at": None}, synchronize_session=False)

        user.deleted_at = None
        user.updated_at = now
        db.commit()
        db.refresh(user)

        return user
    
    @staticmethod
    def restore_list(db: Session, list_id: str) -> Optional[TodoList]:
        """
        Restore a soft-deleted todo list.
        
        Args:
            db: Database session
            list_id: List UUID
            
        Returns:
            Restored list or None if not found
        """
        todo_list = db.query(TodoList).filter(
            TodoList.id == list_id,
            TodoList.deleted_at.isnot(None)
        ).first()
        
        if not todo_list:
            return None
        
        todo_list.deleted_at = None
        todo_list.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(todo_list)
        
        return todo_list
    
    @staticmethod
    def restore_item(db: Session, item_id: str) -> Optional[TodoItem]:
        """
        Restore a soft-deleted todo item.
        
        Args:
            db: Database session
            item_id: Item UUID
            
        Returns:
            Restored item or None if not found
        """
        item = db.query(TodoItem).filter(
            TodoItem.id == item_id,
            TodoItem.deleted_at.isnot(None)
        ).first()
        
        if not item:
            return None
        
        item.deleted_at = None
        item.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(item)
        
        return item
    
    @staticmethod
    def permanent_delete_user(db: Session, user_id: str) -> bool:
        """
        Permanently delete a user (hard delete).
        
        Args:
            db: Database session
            user_id: User UUID
            
        Returns:
            True if deleted, False if not found
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.isnot(None)
        ).first()
        
        if not user:
            return False

        # There is no FK cascade on password_reset_tokens.user_id, so remove
        # the user's tokens explicitly to avoid orphans after a hard delete.
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user_id
        ).delete(synchronize_session=False)
        db.delete(user)
        db.commit()
        return True
    
    @staticmethod
    def permanent_delete_list(db: Session, list_id: str) -> bool:
        """
        Permanently delete a todo list (hard delete).
        
        Args:
            db: Database session
            list_id: List UUID
            
        Returns:
            True if deleted, False if not found
        """
        todo_list = db.query(TodoList).filter(
            TodoList.id == list_id,
            TodoList.deleted_at.isnot(None)
        ).first()
        
        if not todo_list:
            return False
        
        db.delete(todo_list)
        db.commit()
        return True
    
    @staticmethod
    def permanent_delete_item(db: Session, item_id: str) -> bool:
        """
        Permanently delete a todo item (hard delete).
        
        Args:
            db: Database session
            item_id: Item UUID
            
        Returns:
            True if deleted, False if not found
        """
        item = db.query(TodoItem).filter(
            TodoItem.id == item_id,
            TodoItem.deleted_at.isnot(None)
        ).first()
        
        if not item:
            return False
        
        db.delete(item)
        db.commit()
        return True
