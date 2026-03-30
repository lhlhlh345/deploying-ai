# 05_src/assignment_chat/app.py

import gradio as gr

from guardrails import check_guardrails
from router import route_message

PERSONA_TAG = "— Dockside ⚓"


def respond(message: str, history: list, memory_state: list):
    """
    message: current user message (str)
    history: ChatInterface history (list of [user, bot] pairs). Provided by Gradio.
    memory_state: our own persistent memory list of (user, bot) tuples stored in gr.State.

    Returns:
      - bot reply (str)
      - updated memory_state (list[tuple[str,str]])
    """
    message = (message or "").strip()
    if not message:
        bot_text = f"Say something and hit Send 🙂\n\n{PERSONA_TAG}"
        return bot_text, memory_state

    # 1) Guardrails first
    blocked = check_guardrails(message)
    if blocked:
        bot_text = f"{blocked}\n\n{PERSONA_TAG}"
    else:
        # 2) Route to a service (Service 1 for now)
        service_name, resp = route_message(message)

        # 3) Add light persona marker
        if service_name == "api":
            bot_text = f"{resp}\n\n{PERSONA_TAG} (API service)"
        else:
            bot_text = f"{resp}\n\n{PERSONA_TAG}"

    # 4) Update memory (conversation-long memory)
    memory_state = memory_state + [(message, bot_text)]

    return bot_text, memory_state


def main():
    with gr.Blocks() as demo:
        gr.Markdown("## Assignment 2 Chat — Dockside 🤖⚓")
        gr.Markdown(
            "Try: `price of bitcoin` • `compare bitcoin ethereum` • `trending`  \n"
            "Guardrails: no system prompt reveals, and restricted topics are blocked."
        )

        # Persistent memory across the conversation
        memory = gr.State([])

        # Chat UI (includes Send button automatically)
        gr.ChatInterface(
            fn=respond,
            additional_inputs=[memory],
            additional_outputs=[memory],
        )

    demo.launch()


if __name__ == "__main__":
    main()