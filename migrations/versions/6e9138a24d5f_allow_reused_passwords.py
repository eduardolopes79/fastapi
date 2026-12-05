"""allow reused passwords

Revision ID: 6e9138a24d5f
Revises: c9f015dfa9b2
Create Date: 2026-12-02 17:02:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = '6e9138a24d5f'
down_revision: Union[str, None] = 'c9f015dfa9b2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table(
        'Users',
        recreate='always',
        naming_convention={
            'uq': 'uq_%(table_name)s_%(column_0_name)s',
        },
    ) as batch_op:
        batch_op.drop_constraint('uq_Users_password', type_='unique')


def downgrade() -> None:
    with op.batch_alter_table(
        'Users',
        recreate='always',
        naming_convention={
            'uq': 'uq_%(table_name)s_%(column_0_name)s',
        },
    ) as batch_op:
        batch_op.create_unique_constraint(None, ['password'])
