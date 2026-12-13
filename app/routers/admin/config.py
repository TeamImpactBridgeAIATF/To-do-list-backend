"""
Admin System Configuration Router

Endpoints for system-wide configuration and settings.
This is a placeholder for future configuration features.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.admin import (
    SystemConfigResponse,
    SystemConfigUpdateRequest,
)
from app.core.permissions import require_permission
from app.core.roles import Permission

router = APIRouter(prefix="/api/admin/config", tags=["admin-config"])


@router.get("", response_model=SystemConfigResponse)
def get_system_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.CONFIG_READ)),
):
    """
    Get current system configuration.
    
    **Required Permission:** `config:read`
    
    **Note:** This is a placeholder. Configuration is currently hardcoded.
    Future versions will store config in database or configuration files.
    """
    # Placeholder response with default values
    return SystemConfigResponse(
        maintenance_mode=False,
        registration_enabled=True,
        max_lists_per_user=100,
        max_items_per_list=1000,
    )


@router.put("", response_model=SystemConfigResponse)
def update_system_config(
    body: SystemConfigUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.CONFIG_UPDATE)),
):
    """
    Update system configuration.
    
    **Required Permission:** `config:update`
    
    **Note:** There is no persistent config store yet. This endpoint returns
    501 and saves nothing rather than acknowledging a write it never made.
    
    **Request Body Example:**
    ```json
    {
        "maintenance_mode": false,
        "registration_enabled": true,
        "max_lists_per_user": 150,
        "max_items_per_list": 2000
    }
    ```
    """
    # There is no persistent config store yet. Silently echoing the values
    # back would make clients believe a write was saved, so fail explicitly.
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Configuration updates are not implemented; no changes were saved",
    )
