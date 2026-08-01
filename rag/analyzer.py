# rag/analyzer.py

import json

from config import LLM


def analyze_conversation(state):

    messages = state["messages"]

    history = "\n".join([
        f"{m.type}: {m.content}"
        for m in messages[-8:]
    ])

    prompt = f"""
You are analyzing a customer support conversation.

Conversation:
{history}

Current active topic:
{state.get("active_topic")}

Current mode:
{state.get("conversation_mode", "normal")}

Your job:

Understand the latest user message in context.

Determine:

- is this a greeting?
- is this a support question?
- is this continuing a previous topic?
- is this a completely new topic?
- is the message too vague?
- should retrieval happen?
- should clarification happen?

VERY IMPORTANT:

Do NOT assume entities.

Examples:
"איך מגיעים למיכה"
→ unclear entity

"חשבוניות"
→ vague support topic

"מכשיר לא עובד"
→ support issue

Return ONLY one JSON object.

Rules:
- action MUST contain exactly ONE value.
- Never combine values.
- Never use "/".
- Do not add explanations.

Allowed actions:
"greeting"
"rag"
"clarify"
"reject"

Example:

{{
  "intent": "greeting",
  "action": "greeting",
  "topic": null,
  "is_new_topic": false,
  "needs_clarification": false,
  "clarification_reason": ""
}}

"""

    response = LLM.invoke(prompt)

    try:

        result = json.loads(response.content)

        action = result.get("action", "")

        if "/" in action:
            action = action.split("/")[0]

            result["action"] = action

        return result


    except Exception:


        print("FAILED TO PARSE:", response.content)

        return {{
            "intent": "support",
            "action": "clarify",
            "topic": None,
            "is_new_topic": True,
            "needs_clarification": True,
            "clarification_reason": "parse_error"
        }}
