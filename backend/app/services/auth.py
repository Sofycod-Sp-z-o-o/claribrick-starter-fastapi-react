"""Sign-in and server-side sessions (table sessions; 8 hours of inactivity)."""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    burn_verification_time,
    hash_password,
    needs_rehash,
    new_session_token,
    session_id_of,
    verify_password,
)
from app.models import User, UserSession
from app.services.users import get_by_email


def now() -> datetime:
    return datetime.now(UTC)


def ttl() -> timedelta:
    return timedelta(hours=get_settings().session_ttl_hours)


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = get_by_email(db, email)
    if user is None:
        burn_verification_time(password)
        return None
    if not verify_password(password, user.password_hash):
        return None
    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)
        db.commit()
    return user


def create_session(db: Session, user_id: uuid.UUID) -> str:
    """Stores a session and returns the cookie value (only its hash is stored)."""
    token = new_session_token()
    db.add(UserSession(id=session_id_of(token), user_id=user_id, expires_at=now() + ttl()))
    db.commit()
    return token


def user_for_session(db: Session, token: str) -> User | None:
    """The user of a valid session; each use moves the end of the session 8 hours ahead. An expired session is removed."""
    row = db.scalar(select(UserSession).where(UserSession.id == session_id_of(token)))
    if row is None:
        return None
    if row.expires_at <= now():
        db.delete(row)
        db.commit()
        return None
    row.expires_at = now() + ttl()
    user = db.get(User, row.user_id)
    db.commit()
    return user


def end_session(db: Session, token: str) -> None:
    db.execute(delete(UserSession).where(UserSession.id == session_id_of(token)))
    db.commit()


def purge_expired(db: Session) -> int:
    removed = list(
        db.scalars(
            delete(UserSession).where(UserSession.expires_at <= now()).returning(UserSession.id)
        )
    )
    db.commit()
    return len(removed)
