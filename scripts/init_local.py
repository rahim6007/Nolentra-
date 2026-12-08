"""Create local-only PostgreSQL settings without printing or replacing credentials."""

import os
import secrets
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / ".env"
try:
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print("Using existing .env")
else:
    with os.fdopen(fd, "w") as stream:
        stream.write(
            (root / ".env.example")
            .read_text()
            .replace("replace-with-random-local-password", secrets.token_hex(32))
        )
    print("Created local settings in .env")
