# 05_src/assignment_chat/router.py
import re

from api_service import get_coin_price_summary, get_top_trending_summary

# Map common user mentions -> CoinGecko IDs
COIN_ALIASES = {
    "bitcoin": "bitcoin",
    "btc": "bitcoin",
    "ethereum": "ethereum",
    "eth": "ethereum",
    "solana": "solana",
    "sol": "solana",
    "dogecoin": "dogecoin",
    "doge": "dogecoin",
    "cardano": "cardano",
    "ada": "cardano",
}

SUPPORTED_VS = {"usd", "cad", "eur", "gbp", "jpy"}


def _detect_vs_currency(text: str, default: str = "cad") -> str:
    """
    Detect currency like: 'in USD', 'usd', '$' (optional), 'CAD', etc.
    Defaults to CAD if not found.
    """
    t = text.lower()

    # explicit currency codes
    for cur in SUPPORTED_VS:
        if re.search(rf"\b{cur}\b", t):
            return cur

    # simple heuristics (optional)
    if "us dollars" in t or "u.s." in t:
        return "usd"
    if "canadian" in t or "cad dollars" in t:
        return "cad"

    return default


def _detect_coins(text: str) -> list[str]:
    t = text.lower()
    found = []

    # Find all aliases present in text, preserve order of appearance roughly
    # (simple approach: iterate aliases and check containment)
    for alias, coin_id in COIN_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", t):
            if coin_id not in found:
                found.append(coin_id)

    return found


def route_message(user_text: str) -> tuple[str, str]:
    """
    Returns (service_name, response_text).
    Service 1 routes: trending, price/compare queries.
    """
    t = user_text.lower()

    # Trending
    if "trending" in t:
        return ("api", get_top_trending_summary(limit=5))

    # Price / Compare
    wants_price = any(k in t for k in ["price", "prices", "compare", "vs", "versus"])
    coins = _detect_coins(t)

    if wants_price or coins:
        if not coins:
            coins = ["bitcoin"]  # default

        vs_currency = _detect_vs_currency(t, default="cad")
        return ("api", get_coin_price_summary(coins, vs_currency=vs_currency))

    return ("chat", "Try: `price of bitcoin in usd`, `compare btc eth in cad`, or `trending`.")