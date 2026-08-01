
from langchain_core.messages import AIMessage

from config import LLM

from rag.analyzer import analyze_conversation
from rag.clarification import generate_clarification
from rag.prompts import RAG_PROMPT
from rag.retriever import retrieve_docs


def run_rag(state):

    messages = state["messages"]

    latest_user_message = messages[-1].content

    analysis = analyze_conversation(state)

    print("ANALYSIS:", analysis)

    action = analysis["action"]
    print("ACTION:", action)
    # =====================================
    # GREETING
    # =====================================

    if action == "greeting":

        return {
            **state,

            "conversation_mode": "normal",

            "last_intent": "greeting",

            "messages": state["messages"] + [
                AIMessage(
                    content="שלום! איך אפשר לעזור?"
                )
            ]
        }

    # =====================================
    # CLARIFICATION
    # =====================================

    if action == "clarify":

        clarification = generate_clarification(
            latest_user_message,
            analysis.get("clarification_reason")
        )

        attempts = state.get(
            "clarification_attempts",
            0
        ) + 1

        if attempts >= 3:

            clarification = (
                "אני עדיין מתקשה להבין את הבקשה. "
                "אפשר לנסח מחדש בצורה מפורטת יותר?"
            )

        return {
            **state,

            "conversation_mode": "clarification",

            "clarification_attempts": attempts,

            "active_topic": analysis.get("topic"),

            "last_intent": "clarify",

            "messages": state["messages"] + [
                AIMessage(content=clarification)
            ]
        }

    # =====================================
    # REJECT
    # =====================================

    if action == "reject":

        return {
            **state,

            "conversation_mode": "normal",

            "clarification_attempts": 0,

            "last_intent": "reject",

            "messages": state["messages"] + [
                AIMessage(
                    content="השאלה לא קשורה למערכת."
                )
            ]
        }

    # =====================================
    # RAG
    # =====================================

    if action == "rag":

        query = latest_user_message

        docs = retrieve_docs(query)

        if not docs:

            return {
                **state,

                "conversation_mode": "normal",

                "clarification_attempts": 0,

                "messages": state["messages"] + [
                    AIMessage(
                        content=(
                            "אין לי מספיק מידע במסמכים "
                            "כדי לענות על זה."
                        )
                    )
                ]
            }

        context = "\n\n".join([
            d.page_content for d in docs
        ])

        prompt = RAG_PROMPT.invoke({

            "messages": messages,

            "context": context,

            "language": state.get(
                "language",
                "Hebrew"
            ),

            "conversation_mode": state.get(
                "conversation_mode",
                "normal"
            )
        })

        response = LLM.invoke(prompt)

        return {
            **state,

            "conversation_mode": "normal",

            "clarification_attempts": 0,

            "active_topic": analysis.get("topic"),

            "last_intent": "rag",

            "messages": state["messages"] + [
                AIMessage(
                    content=response.content
                )
            ]
        }

    return state
