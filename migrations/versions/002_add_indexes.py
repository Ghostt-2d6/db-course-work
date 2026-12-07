"""Add B-tree, composite, and partial indexes for core query workloads.

Revision ID: 002_add_indexes
Revises: 001_initial_schema
Create Date: 2026-12-07 19:20:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002_add_indexes"
down_revision: Union[str, None] = "001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "idx_movies_release_year",
        "movies",
        ["release_year"],
        unique=False,
    )
    op.create_index(
        "idx_ratings_movie_id_score",
        "ratings",
        ["movie_id", "score"],
        unique=False,
    )
    op.create_index(
        "idx_users_active_email",
        "users",
        ["email"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_index(
        "idx_user_movie_statuses_user_status",
        "user_movie_statuses",
        ["user_id", "status"],
        unique=False,
    )
    op.create_index(
        "idx_rating_history_rating_id_changed_at",
        "rating_history",
        ["rating_id", sa.text("changed_at DESC")],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_rating_history_rating_id_changed_at", table_name="rating_history")
    op.drop_index("idx_user_movie_statuses_user_status", table_name="user_movie_statuses")
    op.drop_index("idx_users_active_email", table_name="users")
    op.drop_index("idx_ratings_movie_id_score", table_name="ratings")
    op.drop_index("idx_movies_release_year", table_name="movies")
