import os
from pathlib import Path

def load_secrets_if_present():
    """
    Loads key=value lines from 05_src/.secrets into os.environ if not already set.
    """
    secrets_path = Path(__file__).resolve().parents[2] / ".secrets"  # 05_src/.secrets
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

def require_gateway_key():
    if not os.getenv("API_GATEWAY_KEY"):
        raise RuntimeError(
            "API_GATEWAY_KEY is not set.\n"
            "Put it in 05_src/.secrets as API_GATEWAY_KEY=... or set it in your shell."
        )