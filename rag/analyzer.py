# rag/analyzer.py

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


def clean_json_response(content: str):
    """
    Extract JSON even if model returns:

    ```json
    {...}
    ```
    """

    content = content.strip()

    if "```" in content:
        content = re.sub(
            r"```(?:json)?",
            "",
            content
        )
        content = content.replace(
            "```",
            ""
        )

    start = content.find("{")
    end = content.rfind("}")

    if start != -1 and end != -1:
        return content[start:end + 1]

    return content


def default_result():
    return {
        "intent": "support",
        "action": "clarify",
        "needs_clarification": True,
        "clarification_reason": ""
    }


def analyze_conversation(state):
    messages = state.get(
        "messages",
        []
    )

    if not messages:
        return default_result()

    history = "\n".join(
        f"{m.type}: {m.content}"
        for m in messages[-10:]
    )

    latest_message = (
        messages[-1]
        .content
        .strip()
    )
    support_patterns = [
        "support",
        "invoice",
        "password",
        "login",
        "billing",
        "payment",
        "refund",
        "account",
        "contact"
    ]

    if any(
            word in latest_message.lower()
            for word in support_patterns
    ):
        return {
            "intent": "support",
            "action": "rag",
            "needs_clarification": False,
            "clarification_reason": ""
        }


    conversation_mode = state.get(
        "conversation_mode",
        "normal"
    )

    prompt = f"""
    You are the intent classifier for a customer support RAG assistant.

    Your task is to classify ONLY the latest user message.

    Conversation history:
    {history}

    Current conversation mode:
    {conversation_mode}

    Rules:

    1. If the conversation mode is "clarification",
    the latest user message may be answering the assistant's previous question.

    Example:

    Assistant:
    Which invoice?

    User:
    The latest one.

    Output:
    {{
      "intent":"support",
      "action":"rag",
      "needs_clarification":false,
      "clarification_reason":""
    }}

    2. Company-related questions are NEVER irrelevant.

    3. Very short support messages may still require clarification.

    Examples:

    "invoice"
    "password"
    "login"
    "refund"

    These are support requests but usually require clarification.

    4. Greetings are ONLY greetings.

    Examples:

    hello
    hi
    good morning

    The following is NOT a greeting:

    How do I contact support?

    5. If the message is unrelated to customer support,
    classify it as irrelevant.

    Allowed intents:

    - greeting
    - support
    - thanks
    - goodbye
    - irrelevant

    Allowed actions:

    - greeting
    - rag
    - clarify
    - reject

    Return ONLY valid JSON.

    {{
        "intent":"",
        "action":"",
        "needs_clarification":false,
        "clarification_reason":""
    }}
    """

    response = LLM.invoke(prompt)

    try:

        cleaned = clean_json_response(
            response.content
        )

        result = json.loads(
            cleaned
        )


    except Exception as e:

        print(
            "Analyzer JSON ERROR:",
            e
        )

        print(
            response.content
        )

        return default_result()

    # ----------------------------
    # Normalize output
    # ----------------------------

    if result.get("intent") not in ALLOWED_INTENTS:
        result["intent"] = "support"

    if result.get("action") not in ALLOWED_ACTIONS:
        result["action"] = "clarify"

    # ----------------------------
    # Deterministic rules
    # ----------------------------

    intent = result["intent"]
    action = result["action"]

    # greeting consistency

    if intent == "greeting":

        result["action"] = "greeting"
        result["needs_clarification"] = False



    # irrelevant consistency

    elif intent == "irrelevant":

        result["action"] = "reject"
        result["needs_clarification"] = False



    # clarification continuation

    elif (
            conversation_mode == "clarification"
            and len(latest_message.split()) >= 3
    ):

        result["intent"] = "support"
        result["action"] = "rag"
        result["needs_clarification"] = False



    # support short messages

    elif (
            intent == "support"
            and len(latest_message.split()) <= 2
            and action == "rag"
    ):

        result["action"] = "clarify"
        result["needs_clarification"] = True

        if not result.get(
                "clarification_reason"
        ):
            result["clarification_reason"] = (
                "missing_information"
            )

    return result