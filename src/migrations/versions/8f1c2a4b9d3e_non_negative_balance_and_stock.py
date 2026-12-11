"""CHECK balance >= 0 и stock >= 0

Revision ID: 8f1c2a4b9d3e
Revises:
Create Date: 2026-12-11 12:00:00
"""
from alembic import op

revision = "8f1c2a4b9d3e"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_check_constraint("ck_users_balance_non_negative", "users", "balance >= 0")
    op.create_check_constraint("ck_products_stock_non_negative", "products", "stock >= 0")

def downgrade():
    op.drop_constraint("ck_products_stock_non_negative", "products", type_="check")
    op.drop_constraint("ck_users_balance_non_negative", "users", type_="check")
