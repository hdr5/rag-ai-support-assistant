from langchain_core.messages import AIMessage

from rag.clarification import generate_clarification


def handle_clarification(
    state: dict,
    latest_message: str,
    analysis: dict
) -> dict:

    # מעבירים את ההודעות הקודמות כדי להבין את ההקשר של השיחה
    clarification = generate_clarification(
        latest_message=latest_message,
        reason=analysis.get("clarification_reason"),
        messages=state.get("messages", [])
    )

    attempts = state.get(
        "clarification_attempts",
        0
    ) + 1

    if attempts >= 3:
        clarification = (
            "I'm having trouble understanding your request. "
            "Could you describe the issue in a bit more detail?"
        )

    return {
        **state,
        "conversation_mode": "clarification",
        "clarification_attempts": attempts,
        "messages": state["messages"] + [
            AIMessage(content=clarification)
        ]
    }