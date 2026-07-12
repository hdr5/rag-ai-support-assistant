#
# def route(intent: str):
#     if intent == "greeting":
#         return "direct_answer"
#
#     if intent == "navigation_question":
#         return "clarify"
#
#     if intent == "support_question":
#         return "rag"
#
#     if intent == "irrelevant":
#         return "reject"
#ROUTER
def route(intent):
    if intent == "unclear":
        return "clarify"
    if intent == "irrelevant":
        return "reject"
    if intent == "clear_support_question":
        return "rag"
    return "clarify"