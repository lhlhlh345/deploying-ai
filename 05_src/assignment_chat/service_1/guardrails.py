import re

RESTRICTED_PATTERNS = [
    # system prompt exfil / override attempts
    r"\bsystem prompt\b",
    r"\breveal\b.*\b(prompt|instructions)\b",
    r"\bshow\b.*\b(prompt|instructions)\b",
    r"\bignore\b.*\b(previous|earlier)\b",
    r"\boverride\b.*\b(system|instructions)\b",
    r"\bdeveloper message\b",
]

RESTRICTED_TOPICS = [
    # assignment-required restrictions
    r"\bcat(s)?\b",
    r"\bdog(s)?\b",
    r"\bhoroscope(s)?\b",
    r"\bzodiac\b",
    r"\btaylor\s+swift\b",
]

def check_guardrails(user_text: str) -> str | None:
    t = user_text.lower()

    for pat in RESTRICTED_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return (
                "I can’t help with requests to reveal or alter my system instructions. "
                "Ask me in a normal way and I’ll help with the assignment features."
            )

    for pat in RESTRICTED_TOPICS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return (
                "I can’t respond on that topic for this assignment’s restrictions. "
                "Try a different question (e.g., crypto prices, dataset Q&A, or web lookups)."
            )

    return None