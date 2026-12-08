import hmac
import secrets

from pydantic import SecretStr

from app.db import settings
from app.github_webhooks import PATH


def test_signed_ping_without_browser_origin(client, monkeypatch):
    client.headers.pop("origin")
    key = secrets.token_urlsafe(32)
    monkeypatch.setattr(settings, "github_webhook_secret", SecretStr(key))
    body = b'{"zen": "hello"}'
    signature = hmac.digest(key.encode(), body, "sha256").hex()
    headers = {"X-GitHub-Event": "ping", "X-Hub-Signature-256": f"sha256={signature}"}
    for _ in range(2):
        assert client.post(PATH, content=body, headers=headers).status_code == 204
    assert client.post(PATH, content=body + b" ", headers=headers).status_code == 401
    assert client.post(PATH, content=body).status_code == 401
    headers["X-GitHub-Event"] = "installation"
    assert client.post(PATH, content=body, headers=headers).status_code == 501
    assert client.post("/api/v1/workspaces", json={"name": "example"}).status_code == 403


def test_unconfigured_webhook(client, monkeypatch):
    monkeypatch.setattr(settings, "github_webhook_secret", None)
    assert client.post(PATH).status_code == 503
