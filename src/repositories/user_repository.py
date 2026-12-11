from __future__ import annotations

import uuid

from sqlalchemy import asc, func, or_, select, update
from sqlalchemy.orm import Session

from src.models.user import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_active_by_id(self, user_id: uuid.UUID) -> User | None:
        stmt = select(User).where(
            User.user_id == user_id,
            User.deleted_at.is_(None),
        )
        return self.db.scalar(stmt)

    def get_by_username_or_email(self, username: str, email: str) -> User | None:
        stmt = select(User).where(
            or_(
                User.username == username,
                User.email == email,
            )
        )
        return self.db.scalar(stmt)

    def list_active_users(self, limit: int = 20, offset: int = 0) -> tuple[list[User], int]:
        base_stmt = select(User).where(User.deleted_at.is_(None))
        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        items_stmt = (
            base_stmt.order_by(asc(User.username)).limit(limit).offset(offset)
        )
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create_user(self, username: str, email: str, password_hash: str) -> User:
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def soft_delete_user(self, user_id: uuid.UUID) -> bool:
        stmt = (
            update(User)
            .where(User.user_id == user_id, User.deleted_at.is_(None))
            .values(deleted_at=func.now())
        )
        result = self.db.execute(stmt)
        return (result.rowcount or 0) > 0
