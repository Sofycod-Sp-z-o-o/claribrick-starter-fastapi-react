"""Small helpers shared by the tests."""

import secrets

from sqlalchemy.orm import Session

from app.models import User
from app.services.users import create_user


def new_password() -> str:
    return secrets.token_urlsafe(12)


def make_user(
    db: Session, email: str = "person@example.com", role: str = "user"
) -> tuple[User, str]:
    plain = new_password()
    return create_user(db, email, plain, role), plain
