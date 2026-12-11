"""create todo tables

Revision ID: 771032439212
Revises: 6e9138a24d5f
Create Date: 2026-12-11 15:09:38.499045

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '771032439212'
down_revision: Union[str, None] = '6e9138a24d5f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('todos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=False),
        sa.Column(
            'state',
            sa.Enum('draft', 'todo', 'doing', 'done', 'trash', name='todostate'),
            nullable=False,
        ),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['Users.id']),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade() -> None:
    op.drop_table('todos')
