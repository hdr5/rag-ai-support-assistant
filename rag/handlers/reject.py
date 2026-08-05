from langchain_core.messages import AIMessage


def handle_reject(state: dict) -> dict:

    return {
        **state,
        "conversation_mode": "normal",
        "clarification_attempts": 0,
        "messages": state["messages"] + [
            AIMessage(
                content="I'm designed to answer questions about the company's support documentation. I can't help with unrelated topics."
            )
        ]
    }