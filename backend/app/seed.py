"""`python -m app.seed`: creates ONE administrator. The password is generated, printed once and stored only as an Argon2id hash."""

import secrets
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_sessionmaker
from app.models import User
from app.services.users import create_user, normalize_email


def seed_admin(db: Session, email: str) -> str | None:
    """Returns the new password, or None when an administrator already exists (nothing is changed)."""
    if db.scalar(select(User.id).where(User.role == "admin").limit(1)) is not None:
        return None
    generated = secrets.token_urlsafe(16)
    create_user(db, normalize_email(email), generated, "admin")
    return generated


def main() -> int:
    email = get_settings().seed_admin_email
    with get_sessionmaker()() as db:
        generated = seed_admin(db, email)
    if generated is None:
        print("An administrator already exists. Nothing was changed.")
        return 0
    print(f"Administrator created: {normalize_email(email)}")
    print(f"Password (shown once, save it now): {generated}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
