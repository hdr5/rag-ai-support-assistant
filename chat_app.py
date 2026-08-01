# chat_app.py

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from rag.pipeline import run_rag


SESSION_STORE = {}  # ❗ חובה
from models import State

load_dotenv()


# =========================
# ENTRY POINT (MAIN CHAT)
# =========================
def chat(query, language="Hebrew", session_id="default"):

    if session_id not in SESSION_STORE:
        SESSION_STORE[session_id] = {
            "messages": [],
            "language": language,
            "context": [],
            "session_id": session_id,
            "pending_clarification": None,
            "original_query": ""
        }

    state = SESSION_STORE[session_id]

    state["messages"].append(HumanMessage(content=query))

    state = run_rag(state)

    SESSION_STORE[session_id] = state
    print("STATE AFTER RAG:", state)

    last_msg = state["messages"][-1]
    ai_messages = [m for m in state["messages"] if isinstance(m, AIMessage)]

    if ai_messages:
        return ai_messages[-1].content

    return "..."
    # return last_msg.content if hasattr(last_msg, "content") else str(last_msg)
# =========================
# SLACK / HELP WRAPPER
# =========================
def ask_for_help(query: str, session_id: str = "default", language: str = "Hebrew"):
    """
    Wrapper for Slack or external integrations.
    """

    return chat(
        query=query,
        language=language,
        session_id=session_id
    )

if __name__ == "__main__":

    while True:

        query = input("\nUser: ")

        if query.lower() == "exit":
            break

        answer = chat(query)

        print("\nAI:", answer)