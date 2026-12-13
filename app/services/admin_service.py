"""
Admin Service Layer

Handles privileged operations for user management, including:
- Listing and viewing users
- Updating user roles
- Banning/unbanning users
- User deletion
"""

from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.user import User
from app.models.todo_list import TodoList
from app.models.todo_item import TodoItem
from app.core.roles import Role, can_assign_role
from app.core.security import hash_password


class AdminService:
    """Service for admin user management operations"""
    
    @staticmethod
    def list_users(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        role_filter: Optional[str] = None,
        include_deleted: bool = False
    ) -> tuple[List[User], int]:
        """
        List all users with optional filtering.
        
        Args:
            db: Database session
            skip: Number of records to skip (pagination)
            limit: Max number of records to return
            search: Search term for name/email
            role_filter: Filter by specific role
            include_deleted: Include soft-deleted users
            
        Returns:
            Tuple of (users list, total count)
        """
        query = db.query(User)
        
        # Filter deleted users unless explicitly requested
        if not include_deleted:
            query = query.filter(User.deleted_at.is_(None))
        
        # Apply search filter
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    User.name.ilike(search_term),
                    User.email.ilike(search_term)
                )
            )
        
        # Apply role filter
        if role_filter:
            query = query.filter(User.role == role_filter)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and return
        users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
        
        return users, total
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: str, include_deleted: bool = False) -> Optional[User]:
        """
        Get a user by ID.
        
        Args:
            db: Database session
            user_id: User UUID
            include_deleted: Include soft-deleted users
            
        Returns:
            User object or None
        """
        query = db.query(User).filter(User.id == user_id)
        
        if not include_deleted:
            query = query.filter(User.deleted_at.is_(None))
        
        return query.first()
    
    @staticmethod
    def update_user_role(
        db: Session,
        user_id: str,
        new_role: str,
        admin_role: str
    ) -> Optional[User]:
        """
        Update a user's role.
        
        Args:
            db: Database session
            user_id: Target user's UUID
            new_role: New role to assign
            admin_role: Current admin's role (for permission check)
            
        Returns:
            Updated user object or None if not found/not allowed
            
        Raises:
            ValueError: If admin cannot assign the target role
        """
        # Check if admin can assign this role
        if not can_assign_role(admin_role, new_role):
            raise ValueError(f"You do not have permission to assign role: {new_role}")
        
        # Validate new role
        try:
            Role(new_role)
        except ValueError:
            raise ValueError(f"Invalid role: {new_role}")
        
        # Get user
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.is_(None)
        ).first()
        
        if not user:
            return None
        # Guard the target's *current* role too: an admin must not be able to
        # demote a higher-ranked user via a role they are themselves allowed
        # to assign (e.g. admin -> "user" on a super_admin).
        if not can_assign_role(admin_role, user.role):
            raise ValueError("You do not have permission to modify a user with this role")

        # Update role
        user.role = new_role
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def ban_user(
        db: Session,
        user_id: str,
        actor_role: str,
        reason: Optional[str] = None,
    ) -> Optional[User]:
        """
        Ban a user (set status to 'banned').
        The actor may only act on users of a lower role rank.
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.is_(None)
        ).first()

        if not user:
            return None
        if not can_assign_role(actor_role, user.role):
            raise ValueError("You do not have permission to ban a user with this role")

        user.status = "banned"
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)

        return user
    
    @staticmethod
    def unban_user(db: Session, user_id: str, actor_role: str) -> Optional[User]:
        """
        Unban a user (set status back to 'active').
        The actor may only act on users of a lower role rank.
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.is_(None)
        ).first()

        if not user:
            return None
        if not can_assign_role(actor_role, user.role):
            raise ValueError("You do not have permission to unban a user with this role")

        user.status = "active"
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)

        return user
    
    @staticmethod
    def soft_delete_user(db: Session, user_id: str, actor_role: str) -> Optional[User]:
        """
        Soft delete a user and cascade the soft delete to their lists/items
        so no orphaned active content is left behind. The actor may only act
        on users of a lower role rank.
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.is_(None)
        ).first()

        if not user:
            return None
        if not can_assign_role(actor_role, user.role):
            raise ValueError("You do not have permission to delete a user with this role")

        now = datetime.now(timezone.utc)
        user.deleted_at = now
        user.updated_at = now

        # Cascade to the user's lists and their items using a single UPDATE
        # per table. Items are updated first while their parent lists are
        # still live, so the subquery below selects the right rows.
        list_ids = db.query(TodoList.id).filter(TodoList.user_id == user_id)
        db.query(TodoItem).filter(
            TodoItem.list_id.in_(list_ids),
            TodoItem.deleted_at.is_(None),
        ).update({"deleted_at": now}, synchronize_session=False)
        db.query(TodoList).filter(
            TodoList.user_id == user_id,
            TodoList.deleted_at.is_(None),
        ).update({"deleted_at": now}, synchronize_session=False)

        db.commit()
        db.refresh(user)

        return user
    
    @staticmethod
    def restore_user(db: Session, user_id: str) -> Optional[User]:
        """
        Restore a soft-deleted user.
        
        Args:
            db: Database session
            user_id: User UUID to restore
            
        Returns:
            Restored user object or None if not found
        """
        user = db.query(User).filter(
            User.id == user_id,
            User.deleted_at.isnot(None)
        ).first()
        
        if not user:
            return None
        
        user.deleted_at = None
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def create_admin_user(
        db: Session,
        name: str,
        email: str,
        password: str,
        role: str = Role.ADMIN
    ) -> User:
        """
        Create an admin user (for scripts/setup).
        
        Args:
            db: Database session
            name: User name
            email: User email
            password: Plain text password
            role: Role to assign (default: admin)
            
        Returns:
            Created user object
            
        Raises:
            ValueError: If email already exists or invalid role
        """
        # Check if email exists
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise ValueError(f"Email already registered: {email}")
        
        # Validate role
        try:
            Role(role)
        except ValueError:
            raise ValueError(f"Invalid role: {role}")
        
        # Create user
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=role,
            status="active"
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return user
