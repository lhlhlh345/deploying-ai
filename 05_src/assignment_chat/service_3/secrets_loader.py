import os
from pathlib import Path

def load_secrets_if_present():
    # service_3 is at 05_src/assignment_chat/service_3 -> 05_src is parents[2]
    secrets_path = Path(__file__).resolve().parents[2] / ".secrets"
    if not secrets_path.exists():
        return
    for line in secrets_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip()
        if k and v and k not in os.environ:
            os.environ[k] = v

def require_serpapi_key():
    if not os.getenv("SERPAPI_API_KEY"):
        raise RuntimeError("Missing SERPAPI_API_KEY in 05_src/.secrets")