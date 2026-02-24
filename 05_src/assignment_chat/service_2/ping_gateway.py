# 05_src/assignment_chat/service_2/ping_gateway.py
import os
import socket

from secrets_loader import load_secrets_if_present, require_gateway_key

def main():
    load_secrets_if_present()
    require_gateway_key()

    base_url = os.getenv("API_GATEWAY_BASE_URL", "").strip()
    if not base_url:
        raise RuntimeError("Missing API_GATEWAY_BASE_URL in 05_src/.secrets")

    # Extract hostname for DNS check
    # base_url like: https://HOSTNAME/prod/openai/v1
    hostname = base_url.replace("https://", "").replace("http://", "").split("/")[0]

    print("API_GATEWAY_BASE_URL =", base_url)
    print("Hostname =", hostname)

    try:
        ip = socket.gethostbyname(hostname)
        print("DNS OK ->", ip)
    except Exception as e:
        print("DNS FAILED:", repr(e))
        print("Fix: check network/VPN/DNS or try again later.")
        return

    print("If DNS is OK but embeddings still fail, it may be firewall/proxy blocking HTTPS to that domain.")

if __name__ == "__main__":
    main()