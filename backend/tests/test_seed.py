from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.seed import seed_admin


def test_seed_creates_one_admin_and_returns_the_password_once(db: Session) -> None:
    generated = seed_admin(db, "Admin@Example.com")
    assert generated
    admin = db.scalars(select(User)).one()
    assert (admin.email, admin.role) == ("admin@example.com", "admin")
    assert admin.password_hash.startswith("$argon2id$")
    assert generated not in admin.password_hash


def test_seed_does_nothing_when_an_admin_exists(db: Session) -> None:
    assert seed_admin(db, "admin@example.com")
    assert seed_admin(db, "other@example.com") is None
    assert len(db.scalars(select(User)).all()) == 1
