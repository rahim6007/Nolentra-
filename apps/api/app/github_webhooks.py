import hmac
import re

from fastapi import APIRouter, HTTPException, Request, Response

from .db import settings

router = APIRouter()
PATH = "/api/v1/webhooks/github"


@router.post(PATH, status_code=204)
async def receive(request: Request) -> Response:
    secret = settings.github_webhook_secret
    if secret is None or not secret.get_secret_value():
        raise HTTPException(503, "webhook_unconfigured")
    signatures = request.headers.getlist("x-hub-signature-256")
    if len(signatures) != 1 or not re.fullmatch(r"sha256=[0-9a-f]{64}", signatures[0]):
        raise HTTPException(401, "invalid_signature")

    digest = hmac.new(secret.get_secret_value().encode(), digestmod="sha256")
    size = 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > 25 * 1024 * 1024:
            raise HTTPException(413, "payload_too_large")
        digest.update(chunk)
    if not hmac.compare_digest(digest.hexdigest(), signatures[0][7:]):
        raise HTTPException(401, "invalid_signature")
    if request.headers.getlist("x-github-event") != ["ping"]:
        raise HTTPException(501, "unsupported_event")
    return Response(status_code=204)
