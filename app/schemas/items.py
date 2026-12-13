from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Request Schemas
class CreateItemRequest(BaseModel):
    """Request to create a new todo item"""
    text: str = Field(..., min_length=1, max_length=1000, description="Item text/description")
    position: Optional[int] = Field(default=None, ge=0, description="Position in list (0-based); omit to append")
    due_date: Optional[datetime] = Field(default=None, description="Optional due date/deadline for the item")

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        """Validate and clean text"""
        v = v.strip()
        if not v:
            raise ValueError("Item text cannot be empty or whitespace only")
        return v


class UpdateItemRequest(BaseModel):
    """Request to update an existing todo item"""
    text: Optional[str] = Field(None, min_length=1, max_length=1000, description="Updated item text")
    is_done: Optional[bool] = Field(None, description="Completion status")
    position: Optional[int] = Field(None, ge=0, description="New position in list")
    due_date: Optional[datetime] = Field(None, description="Updated due date (use null to remove)")

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: Optional[str]) -> Optional[str]:
        """Validate and clean text if provided"""
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Item text cannot be empty or whitespace only")
        return v


class ToggleItemRequest(BaseModel):
    """Request to toggle item completion status"""
    is_done: bool = Field(..., description="New completion status")


class ReorderItemsRequest(BaseModel):
    """Request to reorder items in a list"""
    item_ids: list[str] = Field(..., min_length=1, description="Ordered list of item IDs")

    @field_validator("item_ids")
    @classmethod
    def validate_item_ids(cls, v: list[str]) -> list[str]:
        """Validate that all IDs are unique"""
        if len(v) != len(set(v)):
            raise ValueError("Item IDs must be unique")
        return v


# Response Schemas
class ItemResponse(BaseModel):
    """Response schema for a single todo item"""
    id: str
    list_id: str
    text: str
    is_done: bool
    position: int
    due_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ItemListResponse(BaseModel):
    """Response schema for a list of items"""
    items: list[ItemResponse]
    total_count: int
    done_count: int
    pending_count: int


class DeleteItemResponse(BaseModel):
    """Response after deleting an item"""
    message: str
    deleted_item_id: str
