"""Exercise the migrated application in a dedicated PostgreSQL test database."""

import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url

from app.db import settings
from app.main import app

if not (make_url(settings.database_url.get_secret_value()).database or "").endswith("_test"):
    raise RuntimeError("Use a dedicated DATABASE_URL with a database name ending in _test")


@pytest.fixture
def client():
    with TestClient(
        app,
        base_url="https://nolentra.test",
        headers={"Origin": settings.app_origin},
        client=(str(uuid4()), 443),
    ) as c:
        yield c


@pytest.fixture
def credentials():
    return {"email": f"engineer-{uuid4().hex}@example.org", "password": secrets.token_urlsafe(24)}
