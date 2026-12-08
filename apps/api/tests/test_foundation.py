from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import update

from app.auth import COOKIE, digest
from app.db import LoginSession, Repository, sessions

AUTH = "/api/v1/auth/"
SPACES = "/api/v1/workspaces"


def register(client, credentials):
    result = client.post(AUTH + "register", json=credentials)
    assert result.status_code == 201, result.text
    return {"X-CSRF-Token": result.json()["csrf"]}


def test_liveness_and_readiness(client):
    assert client.get("/health/live").json() == {"status": "live"}
    assert client.get("/health/ready").status_code == 200


def test_registration_and_cookie(client, credentials):
    response = client.post(AUTH + "register", json=credentials)
    assert response.status_code == 201
    cookie = response.headers["set-cookie"].lower()
    assert all(
        x in cookie for x in ["__host-nolentra=", "secure", "httponly", "samesite=strict", "path=/"]
    )
    assert client.get(AUTH + "me").json()["email"] == credentials["email"]
    assert client.post(AUTH + "register", json=credentials).status_code == 409


def test_invalid_inputs_are_redacted(client, credentials):
    credentials["password"] = "too-short"
    response = client.post(AUTH + "register", json=credentials)
    assert response.status_code == 422
    assert credentials["password"] not in response.text


def test_origin_and_csrf(client, credentials):
    assert (
        client.post(
            AUTH + "register", json=credentials, headers={"Origin": "https://foreign.test"}
        ).status_code
        == 403
    )
    headers = register(client, credentials)
    assert client.post(SPACES, json={"name": "Team"}).status_code == 403
    assert (
        client.post(SPACES, json={"name": "Team"}, headers={"X-CSRF-Token": "invalid"}).status_code
        == 403
    )
    assert client.post(SPACES, json={"name": "  "}, headers=headers).status_code == 422


def test_rotation_logout_and_login(client, credentials):
    headers = register(client, credentials)
    old = client.cookies[COOKIE]
    response = client.post(AUTH + "refresh", headers=headers)
    assert response.status_code == 200
    fresh = client.cookies[COOKIE]
    assert fresh != old
    assert client.get(AUTH + "me", headers={"Cookie": f"{COOKIE}={old}"}).status_code == 401
    assert client.post(AUTH + "logout", headers=headers).status_code == 403
    assert (
        client.post(AUTH + "logout", headers={"X-CSRF-Token": response.json()["csrf"]}).status_code
        == 204
    )
    assert client.get(AUTH + "me", headers={"Cookie": f"{COOKIE}={fresh}"}).status_code == 401
    assert (
        client.post(
            AUTH + "login", json={**credentials, "password": "incorrect-passphrase"}
        ).status_code
        == 401
    )
    assert client.post(AUTH + "login", json=credentials).status_code == 200


def test_expiry(client, credentials):
    register(client, credentials)
    token = client.cookies[COOKIE]

    async def expire():
        async with sessions.begin() as db:
            await db.execute(
                update(LoginSession)
                .where(LoginSession.digest == digest(token))
                .values(expires_at=datetime.now(UTC) - timedelta(seconds=1))
            )

    client.portal.call(expire)
    assert client.get(AUTH + "me").status_code == 401


def test_workspace_and_repository_isolation(client, credentials):
    assert client.get(SPACES).status_code == 401
    owner = register(client, credentials)
    workspace = client.post(SPACES, json={"name": "  Platform  "}, headers=owner).json()
    wid = workspace["id"]
    assert workspace["role"] == "owner" and workspace["name"] == "Platform"
    assert client.get(SPACES).json() == [workspace]

    async def seed():
        async with sessions.begin() as db:
            repo = Repository(workspace_id=UUID(wid), full_name="example/platform")
            db.add(repo)
            await db.flush()
            return str(repo.id)

    rid = client.portal.call(seed)
    resource = f"/api/v1/repositories/{rid}"
    assert client.get(f"{SPACES}/{wid}/repositories").json() == [client.get(resource).json()]
    client.cookies.clear()
    register(client, {**credentials, "email": f"other-{uuid4().hex}@example.org"})
    assert client.get(SPACES).json() == []
    assert client.get(f"{SPACES}/{wid}/repositories").status_code == 404
    assert client.get(resource).status_code == 404
    assert client.post(SPACES, json={"name": "stale csrf"}, headers=owner).status_code == 403


def test_auth_rate_limit(client, credentials):
    for _ in range(15):
        assert client.post(AUTH + "login", json=credentials).status_code == 401
    assert client.post(AUTH + "login", json=credentials).status_code == 429
