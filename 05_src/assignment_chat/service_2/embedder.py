# 05_src/assignment_chat/service_2/embedder.py

import os
import time
from typing import List

import httpx
from openai import OpenAI
from openai import APIConnectionError, RateLimitError

from secrets_loader import load_secrets_if_present, require_gateway_key


def _client() -> OpenAI:
    load_secrets_if_present()
    require_gateway_key()

    base_url = os.getenv("API_GATEWAY_BASE_URL", "").strip()
    if not base_url:
        raise RuntimeError(
            "Missing API_GATEWAY_BASE_URL.\n"
            "Add it to 05_src/.secrets, e.g.\n"
            "API_GATEWAY_BASE_URL=https://k7uffyq03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1"
        )

    http_client = httpx.Client(timeout=60.0)

    return OpenAI(
        base_url=base_url,
        api_key="any value",
        default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")},
        http_client=http_client,
    )


def embed_texts(texts: List[str], model: str, retries: int = 8) -> List[List[float]]:
    last_err = None

    for attempt in range(retries + 1):
        try:
            client = _client()
            resp = client.embeddings.create(model=model, input=texts)
            return [d.embedding for d in resp.data]

        except RateLimitError as e:
            last_err = e
            if attempt < retries:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise RuntimeError(f"Rate-limited after retries: {last_err}") from last_err

        except APIConnectionError as e:
            last_err = e
            if attempt < retries:
                time.sleep(2.5 * (attempt + 1))
                continue
            raise RuntimeError(f"Connection failed after retries: {last_err}") from last_err

        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"Embedding failed after retries: {last_err}") from last_err


def embed_query(text: str, model: str, retries: int = 8) -> List[float]:
    return embed_texts([text], model=model, retries=retries)[0]