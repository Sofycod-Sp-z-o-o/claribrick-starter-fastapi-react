"""Dependencies: the signed-in user and the role guard."""

from collections.abc import Callable

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ProblemError
from app.db.session import get_db
from app.models import User
from app.services.auth import user_for_session


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """The signed-in user; 401 `not_authenticated` without a valid session."""
    token = request.cookies.get(get_settings().session_cookie_name)
    user = user_for_session(db, token) if token else None
    if user is None:
        raise ProblemError(401, "not_authenticated", "Sign in to continue.")
    return user


def require_role(*roles: str) -> Callable[..., User]:
    """Protects an endpoint by role: `user: User = Depends(require_role("admin"))`. 401 without a session, 403 with the wrong role."""

    def guard(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise ProblemError(403, "forbidden", "Your role cannot do this.")
        return user

    return guard
