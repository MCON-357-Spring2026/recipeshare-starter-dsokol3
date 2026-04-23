"""init

Revision ID: 00cbdad0f7fb
Revises: 
Create Date: 2026-04-16 17:23:18.125627

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '00cbdad0f7fb'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('users', sa.Column('password_hash', sa.String(length=256), nullable=True))


def downgrade():
    op.drop_column('users', 'password_hash')
