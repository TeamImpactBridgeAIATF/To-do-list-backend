"""
Permission-based FastAPI dependencies for route protection.

Use these dependencies to protect routes with role and permission checks.
"""

from fastapi import Depends, HTTPException, status

from app.dependencies import get_current_active_user
from app.models.user import User
from app.core.roles import (
    Permission,
    Role,
    has_permission,
    has_any_permission,
    is_admin_or_above,
    is_super_admin
)


def require_permission(required_permission: Permission):
    """
    Dependency factory to require a specific permission.
    
    Usage:
        @router.get("/admin/users")
        def list_users(admin: User = Depends(require_permission(Permission.USER_READ))):
            ...
    """
    def permission_checker(current_user: User = Depends(get_current_active_user)):
        if not has_permission(current_user.role, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Required: {required_permission.value}"
            )
        return current_user
    return permission_checker


def require_any_permission(*permissions: Permission):
    """
    Dependency factory to require ANY of the specified permissions.
    
    Usage:
        @router.get("/content")
        def view_content(
            user: User = Depends(require_any_permission(
                Permission.LIST_READ_ALL, 
                Permission.ITEM_READ_ALL
            ))
        ):
            ...
    """
    def permission_checker(current_user: User = Depends(get_current_active_user)):
        if not has_any_permission(current_user.role, list(permissions)):
            perm_names = [p.value for p in permissions]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Required any of: {perm_names}"
            )
        return current_user
    return permission_checker


def require_role(*allowed_roles: Role):
    """
    Dependency factory to require specific role(s).
    
    Usage:
        @router.get("/admin")
        def admin_page(admin: User = Depends(require_role(Role.ADMIN, Role.SUPER_ADMIN))):
            ...
    """
    def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role not in [r.value for r in allowed_roles]:
            role_names = [r.value for r in allowed_roles]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {role_names}"
            )
        return current_user
    return role_checker


def require_admin(current_user: User = Depends(get_current_active_user)):
    """
    Dependency to require admin or super_admin role.
    
    Convenience function for common admin check.
    
    Usage:
        @router.get("/admin/dashboard")
        def dashboard(admin: User = Depends(require_admin)):
            ...
    """
    if not is_admin_or_above(current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def require_super_admin(current_user: User = Depends(get_current_active_user)):
    """
    Dependency to require super_admin role only.
    
    Usage:
        @router.post("/admin/config")
        def update_config(admin: User = Depends(require_super_admin)):
            ...
    """
    if not is_super_admin(current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super Admin access required"
        )
    return current_user
