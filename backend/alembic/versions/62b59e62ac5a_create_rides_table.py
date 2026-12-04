"""create rides table

Revision ID: 62b59e62ac5a
Revises: 5e3828b3676d
Create Date: 2026-11-11 12:20:42.880862
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '62b59e62ac5a'
down_revision: Union[str, Sequence[str], None] = '5e3828b3676d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'rides',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('rider_id', sa.Integer(), nullable=False),
        sa.Column('driver_id', sa.Integer(), nullable=True),
        sa.Column('pickup_location', sa.String(length=255), nullable=False),
        sa.Column('drop_location', sa.String(length=255), nullable=False),
        sa.Column('pickup_latitude', sa.Float(), nullable=False),
        sa.Column('pickup_longitude', sa.Float(), nullable=False),
        sa.Column('drop_latitude', sa.Float(), nullable=False),
        sa.Column('drop_longitude', sa.Float(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        ),
        sa.ForeignKeyConstraint(['rider_id'], ['users.id']),
        sa.ForeignKeyConstraint(['driver_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_rides_id', 'rides', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_rides_id', table_name='rides')
    op.drop_table('rides')