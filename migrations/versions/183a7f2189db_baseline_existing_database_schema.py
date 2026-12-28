
"""Baseline existing database schema.

Revision ID: 183a7f2189db
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "183a7f2189db"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # USERS
    op.create_table(
        "users",
        sa.Column(
            "user_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=True,
        ),
    )

    # PRODUCTS
    op.create_table(
        "products",
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),
        sa.Column("product_key", sa.Text(), nullable=False, unique=True),
        sa.Column("source_prod_id", sa.BigInteger()),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("brand", sa.Text()),
        sa.Column("category", sa.Text()),
        sa.Column("description", sa.Text()),
        sa.Column("image_url", sa.Text()),
        sa.Column("tags", sa.Text()),
        sa.Column(
            "review_count",
            sa.Integer(),
            server_default=sa.text("0"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
    )

    # RATINGS
    op.create_table(
        "ratings",
        sa.Column(
            "rating_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("rating", sa.Numeric(3, 1), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="ratings_rating_check",
        ),
        sa.UniqueConstraint(
            "user_id",
            "product_id",
            name="ratings_user_id_product_id_key",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            name="ratings_user_id_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["product_id"],
            ["products.product_id"],
            name="ratings_product_id_fkey",
        ),
    )

    # SEARCH HISTORY
    op.create_table(
        "search_history",
        sa.Column(
            "search_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),
        sa.Column("user_id", sa.BigInteger()),
        sa.Column("anonymous_id", sa.Text()),
        sa.Column("session_id", sa.Text()),
        sa.Column("search_query", sa.Text(), nullable=False),
        sa.Column("clicked_product_id", sa.BigInteger()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            name="search_history_user_id_fkey",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["clicked_product_id"],
            ["products.product_id"],
            name="search_history_clicked_product_id_fkey",
        ),
    )

    # STAGING RECOMMENDATION DATA
    op.create_table(
        "staging_recommendation_data",
        sa.Column("id", sa.BigInteger()),
        sa.Column("prod_id", sa.BigInteger()),
        sa.Column("rating", sa.Numeric(3, 1)),
        sa.Column("review_count", sa.Numeric()),
        sa.Column("category", sa.Text()),
        sa.Column("brand", sa.Text()),
        sa.Column("name", sa.Text()),
        sa.Column("image_url", sa.Text()),
        sa.Column("description", sa.Text()),
        sa.Column("tags", sa.Text()),
    )

    # USER EVENTS
    op.create_table(
        "user_events",
        sa.Column(
            "event_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),
        sa.Column("user_id", sa.BigInteger()),
        sa.Column("product_id", sa.BigInteger()),
        sa.Column("anonymous_id", sa.Text()),
        sa.Column("session_id", sa.Text()),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column(
            "metadata",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "event_type IN "
            "('product_view', 'product_click', 'add_to_cart', "
            "'remove_from_cart', 'buy_now_click', 'purchase', "
            "'wishlist_add')",
            name="user_events_event_type_check",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            name="user_events_user_id_fkey",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["product_id"],
            ["products.product_id"],
            name="user_events_product_id_fkey",
        ),
    )

    # INDEXES
    op.create_index(
        "idx_ratings_product",
        "ratings",
        ["product_id"],
    )
    op.create_index(
        "idx_ratings_user",
        "ratings",
        ["user_id"],
    )
    op.create_index(
        "idx_search_user_time",
        "search_history",
        ["user_id", sa.text("created_at DESC")],
    )
    op.create_index(
        "idx_events_product_type",
        "user_events",
        ["product_id", "event_type"],
    )
    op.create_index(
        "idx_events_type_time",
        "user_events",
        ["event_type", sa.text("created_at DESC")],
    )
    op.create_index(
        "idx_events_user_time",
        "user_events",
        ["user_id", sa.text("created_at DESC")],
    )


def downgrade() -> None:
    raise RuntimeError(
        "Baseline migration cannot be downgraded. "
        "It represents the existing database schema."
    )