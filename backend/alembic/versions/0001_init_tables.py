"""init tables

Revision ID: 0001_init_tables
Revises:
Create Date: 2026-03-24
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_init_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "watchlist_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ticker", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_watchlist_items_id", "watchlist_items", ["id"])
    op.create_index("ix_watchlist_items_ticker", "watchlist_items", ["ticker"])

    op.create_table(
        "trade_orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ticker", sa.String(length=32), nullable=False),
        sa.Column("side", sa.String(length=8), nullable=False),
        sa.Column("order_type", sa.String(length=24), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("external_id", sa.String(length=128), nullable=True),
        sa.Column("parent_order_id", sa.Integer(), nullable=True),
        sa.Column("oco_group", sa.String(length=64), nullable=True),
        sa.Column("trigger_price", sa.Float(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_trade_orders_id", "trade_orders", ["id"])
    op.create_index("ix_trade_orders_ticker", "trade_orders", ["ticker"])
    op.create_index("ix_trade_orders_parent_order_id", "trade_orders", ["parent_order_id"])
    op.create_index("ix_trade_orders_oco_group", "trade_orders", ["oco_group"])


def downgrade() -> None:
    op.drop_index("ix_trade_orders_oco_group", table_name="trade_orders")
    op.drop_index("ix_trade_orders_parent_order_id", table_name="trade_orders")
    op.drop_index("ix_trade_orders_ticker", table_name="trade_orders")
    op.drop_index("ix_trade_orders_id", table_name="trade_orders")
    op.drop_table("trade_orders")
    op.drop_index("ix_watchlist_items_ticker", table_name="watchlist_items")
    op.drop_index("ix_watchlist_items_id", table_name="watchlist_items")
    op.drop_table("watchlist_items")
