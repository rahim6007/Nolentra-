"""Render a proposed private GitHub App manifest for owner review."""

import argparse
import json
from urllib.parse import urlsplit


def manifest(origin: str) -> dict[str, object]:
    url = urlsplit(origin)
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.path
        or url.query
        or url.fragment
    ):
        raise ValueError("Supply a bare HTTPS staging origin")
    return {
        "name": "Nolentra Staging",
        "url": origin,
        "public": False,
        "redirect_url": origin + "/api/v1/github/manifest-return",
        "default_permissions": {"metadata": "read"},
        "default_events": [],
        "setup_url": origin + "/api/v1/github/setup",
        "callback_urls": [origin + "/api/v1/github/authorize"],
        "hook_attributes": {"url": origin + "/api/v1/webhooks/github", "active": False},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    args = parser.parse_args()
    print(json.dumps(manifest(args.origin), indent=2))
