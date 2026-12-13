import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class TodoItem(Base):
    """
    TodoItem model - represents a task/item within a todo list
    
    MVP Fields (8 with soft delete):
    - id: Unique identifier
    - list_id: Foreign key to todo_lists
    - text: Item content/description
    - is_done: Completion status
    - position: Order within list
    - created_at: Creation timestamp
    - updated_at: Last update timestamp
    - deleted_at: Soft delete timestamp
    """
    __tablename__ = "todo_items"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    list_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("todo_lists.id", ondelete="CASCADE"), 
        nullable=False, index=True
    )
    text: Mapped[str] = mapped_column(String(1000), nullable=False)
    is_done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    # Soft delete - when set, item is considered deleted but data is retained
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )

    # Relationships
    todo_list = relationship("TodoList", back_populates="items")

    def __repr__(self):
        status = "deleted" if self.deleted_at else ("done" if self.is_done else "pending")
        return f"<TodoItem(id={self.id}, text={self.text[:30]}..., status={status})>"
