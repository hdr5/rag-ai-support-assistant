#QUERY
from config import LLM


def rewrite_with_context(messages):
    history = "\n".join(
        f"{m.type}: {m.content}" for m in messages[-4:]
    )

    prompt = f"""
Rewrite the last user question into a standalone question.

Conversation:
{history}

Return only the rewritten question.
"""

    return LLM.invoke(prompt).content.strip()


def classify_query(query: str) -> str:
    prompt = f"""
Classify the user message into:
- greeting
- clarification_answer
- support_question
- irrelevant
- new_topic

Query: {query}

Return only the label.
"""

    return LLM.invoke(prompt).content.strip().lower()