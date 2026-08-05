# rag/clarification.py

from config import LLM


def generate_clarification(
    latest_message: str,
    reason: str = None,
    messages: list = None
) -> str:
    # 1. חילוץ הסטוריית השיחה הקרובה לקבלת הקשר (4 הודעות אחרונות)
    history_text = ""
    if messages:
        history_text = "\n".join(
            f"{m.type}: {m.content}"
            for m in messages[-4:]
        )

    # 2. פרומפט מונחה הקשר
    prompt = f"""
You are an intelligent customer support AI.

Recent Conversation History:
{history_text if history_text else "No history available."}

The user sent a short or ambiguous message: "{latest_message}"
Reason: {reason}

Task:
Ask ONE natural, polite, and helpful clarification question that connects the user's short message to the recent context. 
If applicable based on history, offer 2 likely options (e.g., "Are you asking about X or Y?").

Rules:
- Ask only ONE question.
- Keep it concise and conversational (1 sentence).
- Do NOT sound robotic (Never use phrases like "What do you mean by..." or "What does X refer to?").
- Do not answer the user's issue yet, just clarify their intent.
- Return ONLY the question text.
"""

    response = LLM.invoke(prompt)

    return response.content.strip().strip('"')