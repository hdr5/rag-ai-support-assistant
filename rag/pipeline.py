from langchain_core.messages import AIMessage

from config import LLM

from rag.analyzer import analyze_conversation
from rag.clarification import generate_clarification
from rag.prompts import RAG_PROMPT
from rag.query import rewrite_with_context
from rag.retriever import retrieve_docs


def run_rag(state):

    messages = state["messages"]
    latest_user_message = messages[-1].content
    latest = latest_user_message.lower().strip()

    analysis = analyze_conversation(state)

    print("ANALYSIS:", analysis)

    # =====================================
    # UPDATE CONVERSATION STATE
    # =====================================


    if analysis["action"] == "clarify":

        conversation_mode = "clarification"

    else:

        conversation_mode = "normal"

    state = {
        **state,
        "conversation_mode": conversation_mode
    }

    action = analysis["action"]

    print("ACTION:", action)
    print("STATE AFTER ANALYZER:", {
        "conversation_mode": state.get("conversation_mode")
    })

    # ------------------------------------
    # Heuristics (fallback protection)
    # ------------------------------------

    support_patterns = [
        "invoice",
        "billing",
        "payment",
        "refund",
        "subscription",
        "account",
        "login",
        "password",
        "email",
        "order",
        "shipping",
        "delivery",
        "device",
        "error",
        "support",
        "contact"
    ]

    if any(word in latest for word in support_patterns):

        if action == "greeting":
            print("Override greeting -> rag")
            action = "rag"

        elif action == "reject":
            print("Override reject -> rag")
            action = "rag"

    if (
            action == "rag"
            and state.get("conversation_mode") != "clarification"
            and len(latest.split()) <= 2
            and "?" not in latest
    ):
        print("Override rag -> clarify")
        action = "clarify"

    # =====================================
    # GREETING
    # =====================================

    if action == "greeting":

        return {
            **state,

            "conversation_mode": "normal",

            # "last_intent": "greeting",

            "messages": state["messages"] + [
                AIMessage(
                    content=" Hello! How can I help you?"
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
                # "I'm still not sure what you mean. Could you describe your issue in a little more detail?"
                "I'm having trouble understanding your request. Could you describe the issue in a bit more detail?"
            )

        state = {
            **state,
            "conversation_mode": "clarification"
        }

        return {
            **state,

            "conversation_mode": "clarification",

            "clarification_attempts": attempts,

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

            # "last_intent": "reject",

            "messages": state["messages"] + [
                AIMessage(
                    content= "I'm only able to answer questions about the available support documentation."
                )
            ]
        }

    # =====================================
    # RAG
    # =====================================

    if action == "rag":

        print("\nMESSAGES:")
        for m in messages:
            print(m.type, ":", m.content)

        query = rewrite_with_context(messages)
        print("\nLATEST USER:")
        print(messages[-1].content)

        print("\nREWRITTEN QUERY:")
        print(query)

        print("LATEST:", latest_user_message)
        print("QUERY:", query)

        print("\nQUERY:")
        print(query)

        docs = retrieve_docs(query)

        print("\nRETRIEVED DOCUMENTS")

        for i, doc in enumerate(docs, start=1):
            print(f"\n--- Document {i} ---")
            print(doc.page_content[:300])

        if not docs:

            return {
                **state,

                "conversation_mode": "normal",

                "clarification_attempts": 0,

                "messages": state["messages"] + [
                    AIMessage(
                        content="This question is not related to the available documentation."
                    )
                ]
            }

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

        prompt = RAG_PROMPT.invoke({

            "messages": messages,

            "context": context,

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


            # "last_intent": "rag",

            "messages": state["messages"] + [

                AIMessage(
                    content=response.content
                )

            ]

        }

    return state