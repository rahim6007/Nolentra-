import logging
import secrets
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from . import auth, github_webhooks, workspaces
from .db import engine, settings


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await engine.dispose()


app = FastAPI(title="Nolentra API", version="0.1.0", lifespan=lifespan)
app.include_router(github_webhooks.router)
app.include_router(auth.router)
app.include_router(workspaces.router)


@app.middleware("http")
async def boundary(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = secrets.token_hex(8)
    if (
        request.method not in {"GET", "HEAD", "OPTIONS"}
        and (request.method, request.url.path) != ("POST", github_webhooks.PATH)
        and request.headers.get("origin") != settings.app_origin
    ):
        response: Response = JSONResponse({"detail": "invalid_origin"}, status_code=403)
    else:
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001 - public error boundary must omit request data.
            logging.getLogger("nolentra").error("request_failed id=%s", request_id)
            response = JSONResponse({"detail": "internal_error"}, status_code=500)
    response.headers.update(
        {
            "X-Request-ID": request_id,
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        }
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "invalid_input"}, status_code=422)


@app.get("/health/live")
async def live() -> dict[str, str]:
    return {"status": "live"}


@app.get("/health/ready")
async def ready() -> Response:
    try:
        async with engine.connect() as connection:
            revision = await connection.scalar(text("SELECT version_num FROM alembic_version"))
            if revision == "0001_foundation":
                return JSONResponse({"status": "ready"})
    except (SQLAlchemyError, OSError):
        pass
    return JSONResponse({"status": "unavailable"}, status_code=503)
