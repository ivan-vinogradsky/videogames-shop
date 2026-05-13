"""wallet balance and top up requests

Revision ID: 0002_wallet_balance
Revises: 0001_initial
Create Date: 2026-05-13 12:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_wallet_balance"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("balance", sa.Numeric(10, 2), server_default="0", nullable=False),
    )
    op.create_table(
        "top_up_requests",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "status",
            sa.Enum("pending", "approved", "rejected", name="topupstatus", native_enum=False),
            nullable=False,
        ),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("admin_comment", sa.Text(), nullable=True),
        sa.Column("reviewed_by_id", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["reviewed_by_id"], ["users.id"], name=op.f("fk_top_up_requests_reviewed_by_id_users"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_top_up_requests_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_top_up_requests")),
    )
    op.create_index(op.f("ix_top_up_requests_status"), "top_up_requests", ["status"], unique=False)
    op.create_index(op.f("ix_top_up_requests_user_id"), "top_up_requests", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_top_up_requests_user_id"), table_name="top_up_requests")
    op.drop_index(op.f("ix_top_up_requests_status"), table_name="top_up_requests")
    op.drop_table("top_up_requests")
    op.drop_column("users", "balance")
