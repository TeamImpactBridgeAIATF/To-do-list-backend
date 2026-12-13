"""fix_todo_items_timestamp_defaults

Revision ID: c6bc02e3dbfd
Revises: 79b3515eb0d9
Create Date: 2026-12-12 15:08:02.885041

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c6bc02e3dbfd'
down_revision: Union[str, None] = '79b3515eb0d9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # The TodoItem model declares timezone-aware timestamps, but the original
    # create_table used naive DateTime. Align the DB schema with the model.
    # batch_alter_table keeps this portable to SQLite.
    with op.batch_alter_table('todo_items') as batch_op:
        batch_op.alter_column(
            'created_at',
            existing_type=sa.DateTime(),
            type_=sa.DateTime(timezone=True),
            existing_nullable=False,
        )
        batch_op.alter_column(
            'updated_at',
            existing_type=sa.DateTime(),
            type_=sa.DateTime(timezone=True),
            existing_nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table('todo_items') as batch_op:
        batch_op.alter_column(
            'created_at',
            existing_type=sa.DateTime(timezone=True),
            type_=sa.DateTime(),
            existing_nullable=False,
        )
        batch_op.alter_column(
            'updated_at',
            existing_type=sa.DateTime(timezone=True),
            type_=sa.DateTime(),
            existing_nullable=False,
        )
