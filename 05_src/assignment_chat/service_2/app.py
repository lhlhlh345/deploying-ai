# 05_src/assignment_chat/service_2/app.py
# Service 2 ONLY: Gradio chat UI for semantic search over test.csv (Chroma persistent store)

import re
import gradio as gr

from semantic_service import query_csv_semantic

PERSONA = "Dockside Data Diver ⚓📚"


# Same restricted topics as assignment required (applies across whole system; safe to enforce here too)
RESTRICTED_TOPICS = [
    r"\bcat(s)?\b",
    r"\bdog(s)?\b",
    r"\bhoroscope(s)?\b",
    r"\bzodiac\b",
    r"\btaylor\s+swift\b",
]

# Prevent prompt exfil / modification attempts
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
            return "I can’t help with requests to reveal or modify system instructions. Ask a normal dataset question."

    for pat in RESTRICTED_TOPICS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return "That topic is restricted for this assignment. Ask a question about the CSV dataset instead."

    return None


def respond(message: str, history: list, memory_state: list):
    """
    Gradio ChatInterface callback.
    memory_state stores (user, bot) tuples as short-term memory for the session.
    """
    message = (message or "").strip()
    if not message:
        return f"Type a dataset question and hit Send.\n\n— {PERSONA}", memory_state

    blocked = guardrails(message)
    if blocked:
        bot_text = f"{blocked}\n\n— {PERSONA}"
        memory_state = memory_state + [(message, bot_text)]
        return bot_text, memory_state

    # Service 2 semantic search
    result_text = query_csv_semantic(message)

    # Add persona wrapper
    bot_text = (
        f"{result_text}\n\n"
        f"— {PERSONA}\n"
        f"Tip: ask more specifically (e.g., include key terms/fields)."
    )

    memory_state = memory_state + [(message, bot_text)]
    return bot_text, memory_state


def main():
    with gr.Blocks() as demo:
        gr.Markdown("# Service 2 — Semantic Query Chat ⚓📚")
        gr.Markdown(
            "Ask questions about `test.csv`. This chat uses **semantic search** (embeddings + Chroma persistence).\n\n"
            "**Examples:**\n"
            "- `find rows about scholarship`\n"
            "- `international students`\n"
            "- `engineering requirements`\n\n"
            "If you haven’t indexed yet, run:\n"
            "`python 05_src/assignment_chat/service_2/build_index.py`"
        )

        memory = gr.State([])

        gr.ChatInterface(
            fn=respond,
            additional_inputs=[memory],
            additional_outputs=[memory],
        )

    demo.launch()


if __name__ == "__main__":
    main()