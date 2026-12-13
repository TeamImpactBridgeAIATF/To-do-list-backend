from datetime import datetime
from pydantic import BaseModel, Field, field_validator

from app.schemas.items import ItemResponse


class CreateListRequest(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("List name cannot be empty")
        if len(v) > 255:
            raise ValueError("List name must be 255 characters or less")
        return v.strip()


class UpdateListRequest(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("List name cannot be empty")
        if len(v) > 255:
            raise ValueError("List name must be 255 characters or less")
        return v.strip()


class ListResponse(BaseModel):
    id: str
    name: str
    open_items_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ListDetailResponse(BaseModel):
    id: str
    name: str
    open_items_count: int = 0
    created_at: datetime
    updated_at: datetime
    items: list[ItemResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class DeleteListResponse(BaseModel):
    message: str
    deleted_list_id: str
