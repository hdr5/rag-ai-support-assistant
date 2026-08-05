import json
import re

from config import LLM

ALLOWED_INTENTS = {
    "greeting",
    "support",
    "thanks",
    "goodbye",
    "irrelevant"
}

ALLOWED_ACTIONS = {
    "greeting",
    "rag",
    "clarify",
    "reject"
}

GREETINGS = {
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening"
}

THANKS = {
    "thanks",
    "thank you",
    "thank you very much"
}

GOODBYES = {
    "bye",
    "goodbye",
    "see you",
    "see you later"
}


def default_result():
    return {
        "intent": "support",
        "action": "clarify",
        "needs_clarification": True,
        "clarification_reason": "missing_information"
    }


def clean_json_response(content: str) -> str:
    content = content.strip()

    if "```" in content:
        content = re.sub(r"```(?:json)?", "", content)
        content = content.replace("```", "")

    start = content.find("{")
    end = content.rfind("}")

    if start != -1 and end != -1:
        return content[start:end + 1]

    return content


def analyze_conversation(state):
    messages = state.get("messages", [])
    conversation_mode = state.get("conversation_mode", "normal")
    clarification_attempts = state.get("clarification_attempts", 0)

    # 1. יציאה מבלולאת הבהרה אינסופית: אם נכשלו 2 ניסיונות הבהרה ברצף - כופה מעבר ל-RAG
    if conversation_mode == "clarification" and clarification_attempts >= 2:
        return {
            "intent": "support",
            "action": "rag",
            "needs_clarification": False,
            "clarification_reason": ""
        }

    if not messages:
        return default_result()

    latest = messages[-1].content.strip()
    latest_lower = latest.lower()

    # -------------------------
    # Fast deterministic intents
    # -------------------------

    if latest_lower in GREETINGS:
        return {
            "intent": "greeting",
            "action": "greeting",
            "needs_clarification": False,
            "clarification_reason": ""
        }

    if latest_lower in THANKS:
        return {
            "intent": "thanks",
            "action": "greeting",
            "needs_clarification": False,
            "clarification_reason": ""
        }

    if latest_lower in GOODBYES:
        return {
            "intent": "goodbye",
            "action": "greeting",
            "needs_clarification": False,
            "clarification_reason": ""
        }

    history = "\n".join(
        f"{m.type}: {m.content}"
        for m in messages[-8:]
    )

    prompt = f"""
You are an intent classifier for an enterprise customer/employee support RAG system.

Current conversation mode: {conversation_mode}

Conversation history:
{history}

Categorize the latest user message into one of these intents:
1. 'greeting': Pure greetings/farewells (hi, hello, bye, thanks).
2. 'support': Any query, single word, noun, or sentence that refers to organizational topics, business terms, roles, documents, or support requests (e.g., "invoice", "John Doe", "salary", "reset password", "manager").
3. 'irrelevant': Explicitly non-business or unrelated topics (e.g., weather, sports, jokes, cooking).

RULES FOR ACTIONS:
- 'greeting': For greetings, thanks, farewells.
- 'reject': For irrelevant topics.
- 'rag': Whenever the user provides a meaningful phrase, statement of a problem, or question related to support (e.g., "There is a problem with my invoice", "Where can I download my bill?", "I forgot my password").
- 'clarify': ONLY if the user query is purely a single isolated noun with zero context (e.g., "invoice", "password") AND conversation_mode is 'normal'.

CRITICAL RULE FOR TOPIC SWITCHING:
- If the previous conversation was asking for clarification about one topic (e.g. password), but the latest user message introduces a COMPLETELY NEW support topic (e.g. "invoice"), treat it as a NEW support request.
- Set "intent": "support", "action": "clarify" (or "rag"), and reset clarification status.

Return ONLY a valid JSON object matching this structure:
{{
    "intent": "greeting | support | thanks | goodbye | irrelevant",
    "action": "greeting | rag | clarify | reject",
    "needs_clarification": true | false,
    "clarification_reason": "string describing why if needs_clarification is true, else empty"
}}
"""

    response = LLM.invoke(prompt)
    content = response.content.strip()

    if "def " in content or "import " in content:
        print("Analyzer returned code.")
        return default_result()

    try:
        result = json.loads(
            clean_json_response(content)
        )
    except Exception as e:
        print("Analyzer JSON ERROR:", e)
        print(content)
        return default_result()

    # -------------------------
    # Validation & Normalization
    # -------------------------

    if result.get("intent") not in ALLOWED_INTENTS:
        result["intent"] = "support"

    if result.get("action") not in ALLOWED_ACTIONS:
        result["action"] = "clarify"

    # -------------------------
    # Consistency & Guardrail rules (מתוקן - ללא הזחה שגויה)
    # -------------------------

    intent = result["intent"]
    action = result["action"]

    if intent in {"greeting", "thanks", "goodbye"}:
        result["action"] = "greeting"
        result["needs_clarification"] = False

    elif intent == "irrelevant":
        result["action"] = "reject"
        result["needs_clarification"] = False

    # טיפול בתשובות בזמן מצב הבהרה (כגון "YES")
    elif conversation_mode == "clarification":
        result["intent"] = "support"
        result["action"] = "rag"
        result["needs_clarification"] = False
        result["clarification_reason"] = ""

    # הגנה: מילים בודדות במצב רגיל (normal) ב-Support דורשות הבהרה
    elif intent == "support" and len(latest.split()) <= 2 and action == "rag":
        result["action"] = "clarify"
        result["needs_clarification"] = True
        if not result.get("clarification_reason"):
            result["clarification_reason"] = "missing_information"

    return result