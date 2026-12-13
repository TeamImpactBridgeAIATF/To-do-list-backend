"""
Role-Based Access Control (RBAC) System

Defines roles, permissions, and access control logic.
"""

from enum import Enum
from typing import List, Set


class Role(str, Enum):
    """User roles in the system"""
    SUPER_ADMIN = "super_admin"  # Full system access
    ADMIN = "admin"              # User & content management
    MODERATOR = "moderator"      # Content moderation
    USER = "user"                # Standard user (default)


class Permission(str, Enum):
    """Granular permissions for fine-grained access control"""
    
    # User Management
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_BAN = "user:ban"
    
    # Role Management
    ROLE_ASSIGN = "role:assign"
    ROLE_REVOKE = "role:revoke"
    
    # Content Management - Lists
    LIST_READ_ALL = "list:read:all"      # View any user's lists
    LIST_UPDATE_ALL = "list:update:all"  # Edit any user's lists
    LIST_DELETE_ALL = "list:delete:all"  # Delete any user's lists
    
    # Content Management - Items
    ITEM_READ_ALL = "item:read:all"
    ITEM_UPDATE_ALL = "item:update:all"
    ITEM_DELETE_ALL = "item:delete:all"
    
    # Data Recovery
    DATA_RESTORE = "data:restore"        # Restore soft-deleted items
    DATA_PURGE = "data:purge"            # Permanently delete
    
    # System Configuration
    CONFIG_READ = "config:read"
    CONFIG_UPDATE = "config:update"
    
    # Audit & Monitoring
    AUDIT_READ = "audit:read"
    AUDIT_EXPORT = "audit:export"


# Role → Permissions Mapping
ROLE_PERMISSIONS: dict[Role, Set[Permission]] = {
    Role.USER: set(),  # No special permissions - standard user
    
    Role.MODERATOR: {
        # View all content for moderation
        Permission.LIST_READ_ALL,
        Permission.ITEM_READ_ALL,
        Permission.AUDIT_READ,
    },
    
    Role.ADMIN: {
        # User Management
        Permission.USER_READ,
        Permission.USER_CREATE,
        Permission.USER_UPDATE,
        Permission.USER_BAN,
        
        # Content Management (full CRUD on all content)
        Permission.LIST_READ_ALL,
        Permission.LIST_UPDATE_ALL,
        Permission.LIST_DELETE_ALL,
        Permission.ITEM_READ_ALL,
        Permission.ITEM_UPDATE_ALL,
        Permission.ITEM_DELETE_ALL,
        
        # Data Recovery
        Permission.DATA_RESTORE,
        
        # Audit
        Permission.AUDIT_READ,
        Permission.AUDIT_EXPORT,
        
        # Config (read-only)
        Permission.CONFIG_READ,
    },
    
    Role.SUPER_ADMIN: {
        # ALL permissions - full system access
        *Permission,
    },
}


def get_role_permissions(role: Role) -> Set[Permission]:
    """Get all permissions for a role"""
    return ROLE_PERMISSIONS.get(role, set())


def has_permission(user_role: str, required_permission: Permission) -> bool:
    """
    Check if a role has a specific permission.
    
    Args:
        user_role: User's role string
        required_permission: Permission to check
        
    Returns:
        True if user has the permission, False otherwise
    """
    try:
        role = Role(user_role)
        permissions = get_role_permissions(role)
        return required_permission in permissions
    except ValueError:
        # Invalid role defaults to no permissions
        return False


def has_any_permission(user_role: str, required_permissions: List[Permission]) -> bool:
    """
    Check if role has ANY of the required permissions.
    
    Args:
        user_role: User's role string
        required_permissions: List of permissions (need any one)
        
    Returns:
        True if user has at least one permission
    """
    try:
        role = Role(user_role)
        user_perms = get_role_permissions(role)
        return any(perm in user_perms for perm in required_permissions)
    except ValueError:
        return False


def has_all_permissions(user_role: str, required_permissions: List[Permission]) -> bool:
    """
    Check if role has ALL required permissions.
    
    Args:
        user_role: User's role string
        required_permissions: List of permissions (need all)
        
    Returns:
        True if user has all permissions
    """
    try:
        role = Role(user_role)
        user_perms = get_role_permissions(role)
        return all(perm in user_perms for perm in required_permissions)
    except ValueError:
        return False


def can_assign_role(user_role: str, target_role: str) -> bool:
    """
    Check if a user can assign a specific role to others.
    
    Rules:
    - Super admin can assign any role
    - Admin can assign user, moderator (not admin or super_admin)
    - Others cannot assign roles
    
    Args:
        user_role: Current user's role
        target_role: Role to be assigned
        
    Returns:
        True if user can assign the target role
    """
    try:
        current = Role(user_role)
        target = Role(target_role)
        
        # Super admin can assign any role
        if current == Role.SUPER_ADMIN:
            return True
        
        # Admin can assign user or moderator (not admin/super_admin)
        if current == Role.ADMIN:
            return target in [Role.USER, Role.MODERATOR]
        
        # Moderators and users cannot assign roles
        return False
    except ValueError:
        return False


def is_admin_or_above(user_role: str) -> bool:
    """Check if user is admin or super_admin"""
    try:
        role = Role(user_role)
        return role in [Role.ADMIN, Role.SUPER_ADMIN]
    except ValueError:
        return False


def is_super_admin(user_role: str) -> bool:
    """Check if user is super_admin"""
    try:
        role = Role(user_role)
        return role == Role.SUPER_ADMIN
    except ValueError:
        return False
