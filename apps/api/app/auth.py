import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field, SecretStr
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from .db import LoginSession, User, database

router = APIRouter(prefix="/api/v1/auth")
DB = Annotated[AsyncSession, Depends(database)]
COOKIE = "__Host-nolentra"
LIFETIME = timedelta(hours=8)
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_urlsafe(32))


class Credentials(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=12, max_length=256)


class Identity(BaseModel):
    id: UUID
    email: str
    csrf: str


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def csrf(token: str) -> str:
    return hmac.digest(token.encode(), b"nolentra.csrf.v1", "sha256").hex()


async def principal(request: Request, db: DB) -> User:
    token = request.cookies.get(COOKIE, "")
    if len(token) != 43:
        raise HTTPException(401, "session_required")
    user = await db.scalar(
        select(User)
        .join(LoginSession)
        .where(LoginSession.digest == digest(token), LoginSession.expires_at > func.now())
    )
    if not user:
        raise HTTPException(401, "session_required")
    if request.method not in {"HEAD", "GET"} and not secrets.compare_digest(
        csrf(token).encode(), request.headers.get("x-csrf-token", "").encode()
    ):
        raise HTTPException(403, "invalid_csrf")
    return user


CurrentUser = Annotated[User, Depends(principal)]


async def limit(db: AsyncSession, email: str, request: Request) -> None:
    # Count attempts in a separate committed transaction, including failed logins.
    await db.execute(text("DELETE FROM auth_limits WHERE until_at <= now()"))
    for prefix, value, maximum in (
        ("account", email, 15),
        ("peer", request.client.host if request.client else "local", 200),
    ):
        hits = await db.scalar(
            text("""
          INSERT INTO auth_limits VALUES (:key, 1, now() + interval '5 minutes')
          ON CONFLICT (key) DO UPDATE SET hits = auth_limits.hits + 1 RETURNING hits
        """),
            {"key": prefix + digest(value)},
        )
        if hits is not None and hits > maximum:
            await db.commit()
            raise HTTPException(429, "too_many_attempts", headers={"Retry-After": "300"})
    await db.commit()


async def issue(db: AsyncSession, user: User, response: Response) -> Identity:
    token = secrets.token_urlsafe(32)
    await db.execute(delete(LoginSession).where(LoginSession.expires_at <= func.now()))
    db.add(
        LoginSession(digest=digest(token), user_id=user.id, expires_at=datetime.now(UTC) + LIFETIME)
    )
    await db.commit()
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(LIFETIME.total_seconds()),
        httponly=True,
        secure=True,
        samesite="strict",
        path="/",
    )
    return Identity(id=user.id, email=user.email, csrf=csrf(token))


@router.post("/register", status_code=201)
async def register(data: Credentials, request: Request, response: Response, db: DB) -> Identity:
    email = data.email.lower()
    await limit(db, email, request)
    user = User(
        email=email,
        password_hash=await run_in_threadpool(hasher.hash, data.password.get_secret_value()),
    )
    db.add(user)
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409, "registration_unavailable") from None
    return await issue(db, user, response)


@router.post("/login")
async def login(data: Credentials, request: Request, response: Response, db: DB) -> Identity:
    email = data.email.lower()
    await limit(db, email, request)
    user = await db.scalar(select(User).where(User.email == email))
    try:
        await run_in_threadpool(
            hasher.verify, user.password_hash if user else dummy, data.password.get_secret_value()
        )
    except VerifyMismatchError:
        raise HTTPException(401, "invalid_credentials") from None
    if user is None:
        raise HTTPException(401, "invalid_credentials")
    return await issue(db, user, response)


@router.get("/me")
async def me(request: Request, user: CurrentUser) -> Identity:
    return Identity(id=user.id, email=user.email, csrf=csrf(request.cookies[COOKIE]))


async def revoke(request: Request, db: AsyncSession) -> None:
    removed = await db.scalar(
        delete(LoginSession)
        .where(LoginSession.digest == digest(request.cookies[COOKIE]))
        .returning(LoginSession.user_id)
    )
    if removed is None:
        raise HTTPException(401, "session_required")


@router.post("/refresh")
async def refresh(request: Request, response: Response, db: DB, user: CurrentUser) -> Identity:
    await revoke(request, db)
    return await issue(db, user, response)


@router.post("/logout", status_code=204)
async def logout(request: Request, db: DB, user: CurrentUser) -> Response:
    await revoke(request, db)
    await db.commit()
    response = Response(status_code=204)
    response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="strict")
    return response
