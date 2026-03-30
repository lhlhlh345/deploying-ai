# 05_src/assignment_chat/api_service.py
import time
import requests

COINGECKO_BASE = "https://api.coingecko.com/api/v3"
SUPPORTED_VS = {"usd", "cad", "eur", "gbp", "jpy"}


def _get_json(url: str, params: dict | None = None, retries: int = 1, backoff_seconds: float = 1.2) -> dict:
    """
    Small helper with rate-limit handling.
    - retries: number of retries AFTER the first attempt (so retries=1 => max 2 attempts)
    """
    last_err = None

    for attempt in range(retries + 1):
        try:
            r = requests.get(url, params=params, timeout=15)

            # Handle rate limit explicitly
            if r.status_code == 429:
                # Respect Retry-After header if present
                retry_after = r.headers.get("Retry-After")
                if attempt < retries:
                    sleep_s = float(retry_after) if retry_after and retry_after.isdigit() else backoff_seconds * (attempt + 1)
                    time.sleep(sleep_s)
                    continue
                return {"__error__": "rate_limited"}

            r.raise_for_status()
            return r.json()

        except requests.exceptions.RequestException as e:
            last_err = e
            if attempt < retries:
                time.sleep(backoff_seconds * (attempt + 1))
                continue

    return {"__error__": f"request_failed: {type(last_err).__name__ if last_err else 'unknown'}"}


def get_coin_price_summary(coin_ids: list[str], vs_currency: str = "cad") -> str:
    """
    Service 1: API Calls (CoinGecko)
    Transforms output into a natural-language summary (never returns raw JSON).
    """
    vs_currency = (vs_currency or "cad").lower()
    if vs_currency not in SUPPORTED_VS:
        vs_currency = "cad"

    url = f"{COINGECKO_BASE}/simple/price"
    data = _get_json(
        url,
        params={
            "ids": ",".join(coin_ids),
            "vs_currencies": vs_currency,
            "include_24hr_change": "true",
        },
        retries=1,              # retry once
        backoff_seconds=1.5,    # slight backoff
    )

    # Friendly error handling
    if isinstance(data, dict) and data.get("__error__") == "rate_limited":
        return (
            "CoinGecko is rate-limiting requests right now (HTTP 429). "
            "Please wait ~30–60 seconds and try again."
        )

    if isinstance(data, dict) and "__error__" in data:
        return (
            "I couldn’t reach the price service due to a network/API error. "
            "Try again in a moment."
        )

    if not data:
        return "I couldn’t find anything for that. Try: bitcoin, ethereum, solana."

    lines = []
    for coin in coin_ids:
        if coin not in data:
            lines.append(f"- {coin}: not found.")
            continue

        price = data[coin].get(vs_currency)
        chg = data[coin].get(f"{vs_currency}_24h_change")

        if price is None:
            lines.append(f"- {coin}: price unavailable.")
            continue

        if chg is None:
            lines.append(f"- {coin}: {price:,.2f} {vs_currency.upper()} (24h change unavailable)")
        else:
            arrow = "▲" if chg >= 0 else "▼"
            lines.append(f"- {coin}: {price:,.2f} {vs_currency.upper()} ({arrow} {abs(chg):.2f}% / 24h)")

    return "Here’s what I found:\n" + "\n".join(lines)


def get_top_trending_summary(limit: int = 5) -> str:
    url = f"{COINGECKO_BASE}/search/trending"
    data = _get_json(url, retries=1, backoff_seconds=1.5)

    if isinstance(data, dict) and data.get("__error__") == "rate_limited":
        return (
            "CoinGecko is rate-limiting requests right now (HTTP 429). "
            "Please wait ~30–60 seconds and try again."
        )

    if isinstance(data, dict) and "__error__" in data:
        return "I couldn’t reach the trending service due to a network/API error. Try again shortly."

    coins = (data.get("coins") or [])[:limit]
    if not coins:
        return "No trending data available right now."

    lines = []
    for i, item in enumerate(coins, start=1):
        c = item.get("item", {})
        name = c.get("name", "Unknown")
        symbol = c.get("symbol", "?")
        rank = c.get("market_cap_rank", "N/A")
        lines.append(f"{i}. {name} ({symbol}) — rank: {rank}")

    return "Trending coins right now:\n" + "\n".join(lines)