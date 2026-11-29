"""POST /api/auth/login, POST /api/auth/logout, GET /api/auth/session (docs/api-contract.yaml)."""

import logging

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.config import get_settings
from app.core.errors import ProblemError
from app.core.rate_limit import client_address, login_limiter
from app.db.session import get_db
from app.models import User
from app.services import auth as auth_service

router = APIRouter()
logger = logging.getLogger("app.auth")


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254, pattern=r"^[^@\s]+@[^@\s]+$")
    password: str = Field(min_length=1, max_length=1024)


class UserOut(BaseModel):
    id: str
    email: str
    role: str


class SessionOut(BaseModel):
    user: UserOut


def session_out(user: User) -> SessionOut:
    return SessionOut(user=UserOut(id=str(user.id), email=user.email, role=user.role))


def set_session_cookie(response: Response, token: str) -> None:
    s = get_settings()
    response.set_cookie(
        s.session_cookie_name,
        token,
        max_age=s.session_ttl_hours * 3600,
        httponly=True,
        secure=s.cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/api/auth/login")
def login(
    body: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)
) -> SessionOut:
    address = client_address(request)
    login_limiter.check(address)
    user = auth_service.authenticate(db, body.email, body.password)
    if user is None:
        login_limiter.record_failure(address)
        logger.info("sign-in failed", extra={"reason": "invalid_credentials"})
        raise ProblemError(401, "invalid_credentials", "The e-mail or the password is wrong.")
    login_limiter.reset(address)
    set_session_cookie(response, auth_service.create_session(db, user.id))
    logger.info("signed in", extra={"user_id": str(user.id)})
    return session_out(user)


@router.post("/api/auth/logout", status_code=204)
def logout(request: Request, db: Session = Depends(get_db)) -> Response:
    s = get_settings()
    token = request.cookies.get(s.session_cookie_name)
    if token:
        auth_service.end_session(db, token)
    response = Response(status_code=204)
    response.delete_cookie(
        s.session_cookie_name, path="/", httponly=True, secure=s.cookie_secure, samesite="lax"
    )
    return response


@router.get("/api/auth/session")
def session(user: User = Depends(current_user)) -> SessionOut:
    return session_out(user)
