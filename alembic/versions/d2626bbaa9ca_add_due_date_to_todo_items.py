"""add_due_date_to_todo_items

Revision ID: d2626bbaa9ca
Revises: fa438ffd1d89
Create Date: 2026-12-12 20:26:12.879342

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd2626bbaa9ca'
down_revision: Union[str, None] = 'fa438ffd1d89'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add due_date column to todo_items table
    op.add_column('todo_items', sa.Column('due_date', sa.DateTime(timezone=True), nullable=True))
    op.create_index(op.f('ix_todo_items_due_date'), 'todo_items', ['due_date'], unique=False)


def downgrade() -> None:
    # Remove due_date column from todo_items table
    op.drop_index(op.f('ix_todo_items_due_date'), table_name='todo_items')
    op.drop_column('todo_items', 'due_date')
