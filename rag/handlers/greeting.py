from langchain_core.messages import AIMessage

from config import LLM



def handle_greeting(
    state: dict,
    latest_message: str,
    analysis: dict
) -> dict:

    response = LLM.invoke("""
You are a friendly customer support assistant.

The user wrote:

"{latest}"

Detected intent:

{intent}


Reply naturally.

Rules:

- Maximum 20 words.
- Be warm and professional.
- Do not answer support questions.
- If the user greeted you, invite them to describe their issue.
- If the user thanked you, respond politely.
- If the user said goodbye, wish them a nice day.

Return only the reply.
""")

    return {
        **state,
        "conversation_mode": "normal",
        "clarification_attempts": 0,
        "pending_clarification": None,
        "messages": state["messages"] + [
            AIMessage(content=response.content.strip())
        ]
    }