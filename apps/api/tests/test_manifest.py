import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/github_manifest.py"


def test_staging_manifest_is_private_and_read_only():
    output = subprocess.check_output([sys.executable, str(SCRIPT), "https://staging.example.org"])
    manifest = json.loads(output)
    assert manifest["public"] is False
    assert manifest["default_permissions"] == {"metadata": "read"}
    assert manifest["hook_attributes"]["active"] is False
    assert manifest["default_events"] == []
    assert manifest["callback_urls"] == ["https://staging.example.org/api/v1/github/authorize"]


def test_manifest_rejects_insecure_origin():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "http://staging.example.org"],
        check=False,
        capture_output=True,
    )
    assert result.returncode != 0
    assert result.stdout == b""
