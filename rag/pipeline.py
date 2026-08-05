from rag.analyzer import analyze_conversation
from rag.router import route

from rag.handlers.greeting import handle_greeting
from rag.handlers.clarification import handle_clarification
from rag.handlers.reject import handle_reject
from rag.handlers.rag import handle_rag


def run_rag(state):

    analysis = analyze_conversation(state)

    print("\nANALYSIS")
    print(analysis)

    action = route(analysis)

    print("ACTION:", action)

    latest_user_message = state["messages"][-1].content

    if action == "greeting":
        state = handle_greeting(state, latest_user_message, analysis)

    elif action == "clarify":
        state = handle_clarification(
            state,
            latest_user_message,
            analysis
        )

    elif action == "reject":
        state = handle_reject(state)

    else:
        state = handle_rag(state)

    # ---------------------------------------------------------
    # איפוס מצב הבהרה וספירת ניסיונות כאשר מבצעים RAG או Greeting
    # ---------------------------------------------------------
    if action in ["rag", "greeting", "reject"]:
        state["conversation_mode"] = "normal"
        state["clarification_attempts"] = 0

    print("\nSTATE AFTER RAG")

    print({
        "conversation_mode": state.get("conversation_mode"),
        "clarification_attempts": state.get("clarification_attempts", 0),
        "messages": state.get("messages", [])
    })

    return state