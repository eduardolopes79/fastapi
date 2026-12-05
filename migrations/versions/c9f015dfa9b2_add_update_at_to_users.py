"""add update_at to Users

Revision ID: c9f015dfa9b2
Revises: 321485a45a4e
Create Date: 2026-12-02 16:58:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = 'c9f015dfa9b2'
down_revision: Union[str, None] = '321485a45a4e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('Users', recreate='always') as batch_op:
        batch_op.add_column(
            sa.Column(
                'update_at',
                sa.DateTime(),
                server_default=sa.func.now(),
                nullable=False,
            )
        )


def downgrade() -> None:
    with op.batch_alter_table('Users', recreate='always') as batch_op:
        batch_op.drop_column('update_at')
