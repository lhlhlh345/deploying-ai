# 05_src/assignment_chat/service_2/smoke_embed.py
import os
from openai import OpenAI
import httpx

from secrets_loader import load_secrets_if_present, require_gateway_key

def main():
    load_secrets_if_present()
    require_gateway_key()

    base_url = os.getenv("API_GATEWAY_BASE_URL", "").strip()
    if not base_url:
        raise RuntimeError("Missing API_GATEWAY_BASE_URL in 05_src/.secrets")

    # IMPORTANT: increase timeout to avoid flaky network issues
    http_client = httpx.Client(timeout=60.0)

    client = OpenAI(
        base_url=base_url,
        api_key="any value",
        default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")},
        http_client=http_client,
    )

    print("Base URL:", base_url)
    print("Calling embeddings...")

    resp = client.embeddings.create(
        model="text-embedding-3-small",
        input=["hello world"],
    )

    emb = resp.data[0].embedding
    print("✅ Embedding OK. dim =", len(emb))
    print("First 5 values:", emb[:5])

if __name__ == "__main__":
    main()