"""users service."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import ROLES, User


def normalize_email(email: str) -> str:
    return email.strip().lower()


def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == normalize_email(email)))


def create_user(db: Session, email: str, plain_password: str, role: str = "user") -> User:
    if role not in ROLES:
        raise ValueError(f"role must be one of {ROLES}")
    user = User(
        email=normalize_email(email), password_hash=hash_password(plain_password), role=role
    )
    db.add(user)
    db.commit()
    return user
