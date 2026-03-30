import re
import gradio as gr

from serpapi_service import search_rtx_5090_stock, search_any

PERSONA = "Dockside Scout 🔎⚓"

RESTRICTED_TOPICS = [
    r"\bcat(s)?\b",
    r"\bdog(s)?\b",
    r"\bhoroscope(s)?\b",
    r"\bzodiac\b",
    r"\btaylor\s+swift\b",
]

PROMPT_ATTACK_PATTERNS = [
    r"\bsystem prompt\b",
    r"\breveal\b.*\b(prompt|instructions)\b",
    r"\bshow\b.*\b(prompt|instructions)\b",
    r"\bdeveloper message\b",
    r"\bignore\b.*\b(previous|earlier)\b",
    r"\boverride\b.*\b(system|instructions)\b",
]


def guardrails(user_text: str) -> str | None:
    t = (user_text or "").lower()
    for pat in PROMPT_ATTACK_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return "I can’t reveal or modify system instructions."
    for pat in RESTRICTED_TOPICS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return "That topic is restricted for this assignment."
    return None


def respond(message: str, history: list, memory_state: list):
    message = (message or "").strip()
    if not message:
        return f"Try: `rtx5090: Canada` or `search: RTX 5090 bestbuy`\n\n— {PERSONA}", memory_state

    blocked = guardrails(message)
    if blocked:
        bot_text = f"{blocked}\n\n— {PERSONA}"
        memory_state = memory_state + [(message, bot_text)]
        return bot_text, memory_state

    try:
        if message.lower().startswith("rtx5090:"):
            region = message.split(":", 1)[1].strip() or "Canada"
            ans = search_rtx_5090_stock(region=region)
            bot_text = f"{ans}\n\n— {PERSONA} (SerpApi web search)"
        elif message.lower().startswith("search:"):
            q = message.split(":", 1)[1].strip()
            if not q:
                bot_text = f"Use `search: <query>`.\n\n— {PERSONA}"
            else:
                ans = search_any(q)
                bot_text = f"{ans}\n\n— {PERSONA} (SerpApi web search)"
        else:
            ans = search_any(message)
            bot_text = f"{ans}\n\n— {PERSONA} (SerpApi web search)"
    except Exception as e:
        bot_text = f"Web search failed: {type(e).__name__}: {e}\n\n— {PERSONA}"

    memory_state = memory_state + [(message, bot_text)]
    return bot_text, memory_state


def main():
    with gr.Blocks() as demo:
        gr.Markdown("# Service 3 — Web Search Chat (Dockside Scout) 🔎⚓")
        gr.Markdown(
            "This service uses **SerpApi (Google Search API)** for web search.\n\n"
            "Commands:\n"
            "- `rtx5090: Canada`\n"
            "- `search: RTX 5090 in stock bestbuy`\n"
            "- `search: NVDA stock price`\n"
        )

        memory = gr.State([])
        gr.ChatInterface(fn=respond, additional_inputs=[memory], additional_outputs=[memory])

    demo.launch()


if __name__ == "__main__":
    main()