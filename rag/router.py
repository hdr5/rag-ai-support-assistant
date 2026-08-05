from typing import Dict

ALLOWED_ACTIONS = {
    "greeting",
    "rag",
    "clarify",
    "reject"
}


def route(analysis: Dict) -> str:
    """
    Decide which handler should process the request.

    The analyzer determines the intent.
    The router determines the execution path.
    """

    action = analysis.get("action")

    if action in ALLOWED_ACTIONS:
        return action

    return "clarify"