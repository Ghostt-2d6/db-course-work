"""Initial 3NF schema refactored from Lab 2 with rating history, soft delete, and optimistic locking.

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-12-07 19:10:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("user_id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )

    op.create_table(
        "movies",
        sa.Column(
            "movie_id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("release_year", sa.Integer(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("synopsis", sa.Text(), nullable=True),
        sa.Column("poster_url", sa.String(length=500), nullable=True),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("movie_id", name="pk_movies"),
        sa.CheckConstraint("release_year >= 1888", name="ck_movies_release_year"),
        sa.CheckConstraint("duration_minutes > 0", name="ck_movies_duration_minutes"),
        sa.CheckConstraint("version >= 1", name="ck_movies_version"),
    )

    op.create_table(
        "genres",
        sa.Column("genre_id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("genre_id", name="pk_genres"),
        sa.UniqueConstraint("name", name="uq_genres_name"),
    )

    op.create_table(
        "persons",
        sa.Column("person_id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("person_id", name="pk_persons"),
    )

    op.create_table(
        "ratings",
        sa.Column("rating_id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("score", sa.SmallInteger(), nullable=False),
        sa.Column("review_text", sa.Text(), nullable=True),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column(
            "rated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("rating_id", name="pk_ratings"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.user_id"], name="fk_ratings_user_id", ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["movie_id"], ["movies.movie_id"], name="fk_ratings_movie_id", ondelete="CASCADE"
        ),
        sa.UniqueConstraint("user_id", "movie_id", name="uq_ratings_user_movie"),
        sa.CheckConstraint("score BETWEEN 1 AND 10", name="ck_ratings_score"),
        sa.CheckConstraint("version >= 1", name="ck_ratings_version"),
    )

    op.create_table(
        "rating_history",
        sa.Column("history_id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("rating_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("old_score", sa.SmallInteger(), nullable=False),
        sa.Column("new_score", sa.SmallInteger(), nullable=False),
        sa.Column(
            "changed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("history_id", name="pk_rating_history"),
        sa.ForeignKeyConstraint(
            ["rating_id"],
            ["ratings.rating_id"],
            name="fk_rating_history_rating_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            name="fk_rating_history_user_id",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["movie_id"],
            ["movies.movie_id"],
            name="fk_rating_history_movie_id",
            ondelete="CASCADE",
        ),
        sa.CheckConstraint("old_score BETWEEN 1 AND 10", name="ck_rating_history_old_score"),
        sa.CheckConstraint("new_score BETWEEN 1 AND 10", name="ck_rating_history_new_score"),
    )

    op.create_table(
        "user_movie_statuses",
        sa.Column("status_id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("status_id", name="pk_user_movie_statuses"),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            name="fk_user_movie_statuses_user_id",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["movie_id"],
            ["movies.movie_id"],
            name="fk_user_movie_statuses_movie_id",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("user_id", "movie_id", name="uq_user_movie_statuses_user_movie"),
        sa.CheckConstraint(
            "status IN ('WATCH_LATER', 'WATCHED')",
            name="ck_user_movie_statuses_status",
        ),
    )

    op.create_table(
        "movie_genres",
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("genre_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("movie_id", "genre_id", name="pk_movie_genres"),
        sa.ForeignKeyConstraint(
            ["movie_id"], ["movies.movie_id"], name="fk_movie_genres_movie_id", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["genre_id"], ["genres.genre_id"], name="fk_movie_genres_genre_id", ondelete="RESTRICT"
        ),
    )

    op.create_table(
        "movie_directors",
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("person_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("movie_id", "person_id", name="pk_movie_directors"),
        sa.ForeignKeyConstraint(
            ["movie_id"],
            ["movies.movie_id"],
            name="fk_movie_directors_movie_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["person_id"],
            ["persons.person_id"],
            name="fk_movie_directors_person_id",
            ondelete="RESTRICT",
        ),
    )

    op.create_table(
        "movie_actors",
        sa.Column("movie_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("person_id", sa.Integer(), nullable=False),
        sa.Column("role_name", sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint("movie_id", "person_id", name="pk_movie_actors"),
        sa.ForeignKeyConstraint(
            ["movie_id"], ["movies.movie_id"], name="fk_movie_actors_movie_id", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["person_id"],
            ["persons.person_id"],
            name="fk_movie_actors_person_id",
            ondelete="RESTRICT",
        ),
    )


def downgrade() -> None:
    op.drop_table("movie_actors")
    op.drop_table("movie_directors")
    op.drop_table("movie_genres")
    op.drop_table("user_movie_statuses")
    op.drop_table("rating_history")
    op.drop_table("ratings")
    op.drop_table("persons")
    op.drop_table("genres")
    op.drop_table("movies")
    op.drop_table("users")
