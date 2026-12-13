"""
Admin Schemas

Pydantic models for admin endpoints request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ========== User Management Schemas ==========

class UserAdminResponse(BaseModel):
    """Admin view of user details (includes role and status)"""
    id: str
    name: str
    email: EmailStr
    role: str
    status: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    """Paginated list of users"""
    users: List[UserAdminResponse]
    total: int
    skip: int
    limit: int


class RoleUpdateRequest(BaseModel):
    """Request to update a user's role"""
    role: str = Field(..., description="New role: user, moderator, admin, super_admin")


class UserBanRequest(BaseModel):
    """Request to ban a user"""
    reason: Optional[str] = Field(None, max_length=500, description="Optional reason for ban")


class UserActionResponse(BaseModel):
    """Response for user action (ban/unban/delete)"""
    success: bool
    message: str
    user: Optional[UserAdminResponse] = None


# ========== Data Recovery Schemas ==========

class DeletedListResponse(BaseModel):
    """Soft-deleted list details"""
    id: str
    name: str
    user_id: str
    created_at: datetime
    deleted_at: Optional[datetime]
    
    model_config = {"from_attributes": True}


class DeletedItemResponse(BaseModel):
    """Soft-deleted item details"""
    id: str
    text: str
    list_id: str
    is_done: bool
    position: int
    created_at: datetime
    deleted_at: Optional[datetime]
    
    model_config = {"from_attributes": True}


class DeletedUserResponse(BaseModel):
    """Soft-deleted user details"""
    id: str
    name: str
    email: EmailStr
    role: str
    status: str
    created_at: datetime
    deleted_at: Optional[datetime]
    
    model_config = {"from_attributes": True}


class DeletedListsResponse(BaseModel):
    """Paginated list of deleted lists"""
    lists: List[DeletedListResponse]
    total: int
    skip: int
    limit: int


class DeletedItemsResponse(BaseModel):
    """Paginated list of deleted items"""
    items: List[DeletedItemResponse]
    total: int
    skip: int
    limit: int


class DeletedUsersResponse(BaseModel):
    """Paginated list of deleted users"""
    users: List[DeletedUserResponse]
    total: int
    skip: int
    limit: int


class RestoreResponse(BaseModel):
    """Response for restore operation"""
    success: bool
    message: str
    resource_type: str  # "user", "list", or "item"
    resource_id: str


class PermanentDeleteResponse(BaseModel):
    """Response for permanent delete operation"""
    success: bool
    message: str
    resource_type: str  # "user", "list", or "item"
    resource_id: str


# ========== System Config Schemas ==========

class SystemConfigResponse(BaseModel):
    """System configuration (placeholder for future features)"""
    maintenance_mode: bool = False
    registration_enabled: bool = True
    max_lists_per_user: int = 100
    max_items_per_list: int = 1000
    
    model_config = {"from_attributes": True}


class SystemConfigUpdateRequest(BaseModel):
    """Request to update system configuration"""
    maintenance_mode: Optional[bool] = None
    registration_enabled: Optional[bool] = None
    max_lists_per_user: Optional[int] = Field(None, ge=1, le=1000)
    max_items_per_list: Optional[int] = Field(None, ge=1, le=10000)


# ========== Statistics Schemas (for future dashboard) ==========

class SystemStatsResponse(BaseModel):
    """System-wide statistics"""
    total_users: int
    active_users: int
    banned_users: int
    total_lists: int
    total_items: int
    deleted_lists: int
    deleted_items: int
