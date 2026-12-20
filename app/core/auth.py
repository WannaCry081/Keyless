import os
import secrets
from pathlib import Path

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def read_env_file(path: Path) -> dict[str, str]:
    """KEY=value lines; blank lines and # comments skipped, optional quotes stripped."""
    lines = path.read_text().splitlines() if path.exists() else []
    pairs = (line.split("=", 1) for line in lines if "=" in line and not line.lstrip().startswith("#"))
    return {key.strip().removeprefix("export "): value.strip().strip("\"'") for key, value in pairs}


# A real environment variable wins (Docker passes .env in through env_file).
API_KEY = os.environ.get("API_KEY") or read_env_file(ENV_FILE).get("API_KEY")
if not API_KEY:
    raise SystemExit("API_KEY is not set. Run scripts/create_api_key.py and put the key in .env.")


def check_key(
        x_api_key: str | None = Depends(APIKeyHeader(name="x-api-key", auto_error=False)),
        bearer: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False))) -> None:
    """Accept the key the way both SDKs send it: Anthropic uses x-api-key, OpenAI uses a Bearer token."""
    key = x_api_key or (bearer.credentials if bearer else "")
    if not secrets.compare_digest(key.encode(), API_KEY.encode()):
        raise HTTPException(401, "Invalid API key. Use API_KEY from .env.")
