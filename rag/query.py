# from config import LLM
#
#
# def rewrite_with_context(messages):
#     latest = messages[-1].content.strip()
#
#     history = "\n".join(
#         f"{m.type}: {m.content}"
#         for m in messages[-6:]
#     )
#
#     prompt = f"""
# You rewrite ONLY the latest user message.
#
# Your task is to produce a standalone version of the latest user message.
#
# Rules:
#
# - Never answer the user.
# - Never explain.
# - Never apologize.
# - Never ask questions.
# - Never invent information.
# - Never copy text from examples.
# - Never change the user's intent.
# - Only use previous messages to resolve references like:
#   it, this, that, them, the latest one.
#
# If the latest message already stands alone,
# return it unchanged.
#
# Conversation:
#
# {history}
#
# Return ONLY the rewritten user message.
# """
#
#     print("\nHISTORY SENT TO REWRITER")
#     print(history)
#
#     response = LLM.invoke(prompt)
#
#     query = response.content.strip()
#     query = query.replace('"', "").strip()
#
#     print("\nQUERY RETURNED")
#     print(query)
#
#     lower = query.lower()
#     latest_lower = latest.lower()
#
#     # ----------------------------
#     # Reject common hallucinations
#     # ----------------------------
#
#     bad_phrases = [
#         "i don't know",
#         "i don't have enough information",
#         "not enough information",
#         "please clarify",
#         "please rephrase",
#         "could you clarify",
#         "can you clarify",
#         "i'm sorry",
#         "sorry",
#         "as an ai",
#         "how can i help",
#         "i cannot",
#         "i can't",
#         "would you like",
#         "example",
#         "conversation",
#         "assistant:",
#         "user:",
#         "output:"
#     ]
#
#     if any(text in lower for text in bad_phrases):
#         print("Prompt leakage -> fallback")
#         return latest
#
#     # ----------------------------
#     # Reject copied examples
#     # ----------------------------
#
#     fake_examples = {
#         "i forgot my password",
#         "there is a mistake in my invoice",
#         "my device doesn't work",
#         "the latest invoice"
#     }
#
#     if lower in fake_examples:
#         print("Example copied -> fallback")
#         return latest
#
#     # ----------------------------
#     # Too short
#     # ----------------------------
#
#     if len(query.split()) < 2:
#         print("Too short -> fallback")
#         return latest
#
#     # ----------------------------
#     # Too long
#     # ----------------------------
#
#     if len(query.split()) > 40:
#         print("Too long -> fallback")
#         return latest
#
#     # ----------------------------
#     # Must share at least one keyword
#     # ----------------------------
#
#     latest_words = {
#         w.lower()
#         for w in latest.split()
#         if len(w) > 2
#     }
#
#     query_words = {
#         w.lower()
#         for w in query.split()
#         if len(w) > 2
#     }
#
#     if latest_words and latest_words.isdisjoint(query_words):
#         print("Different topic -> fallback")
#         return latest
#
#     return query

from config import LLM


REFERENCE_WORDS = {
    "it",
    "its",
    "this",
    "that",
    "them",
    "they",
    "those",
    "these",
    "there",
    "one",
    "ones",
    "latest",
    "previous",
    "same"
}


YES_NO_WORDS = {
    "yes",
    "yeah",
    "yep",
    "correct",
    "exactly",
    "right",
    "true",
    "ok",
    "okay",
    "sure",
    "no",
    "nope",
    "false"
}


BAD_PHRASES = [
    "i don't know",
    "i don't have enough information",
    "not enough information",
    "please clarify",
    "please rephrase",
    "could you clarify",
    "can you clarify",
    "i'm sorry",
    "sorry",
    "as an ai",
    "how can i help",
    "i cannot",
    "i can't",
    "would you like",
    "assistant:",
    "user:",
    "example",
    "conversation",
    "output:"
]


def should_rewrite(messages):

    latest = messages[-1].content.strip().lower()

    words = set(latest.split())

    if words & YES_NO_WORDS:
        return True

    if words & REFERENCE_WORDS:
        return True

    if len(words) <= 2:
        return True

    return False


def rewrite_with_context(messages):

    latest = messages[-1].content.strip()

    if not should_rewrite(messages):
        return latest

    history = "\n".join(
        f"{m.type}: {m.content}"
        for m in messages[-6:]
    )

    prompt = f"""
Rewrite ONLY the latest user message.

Your task is to make the latest message standalone.

Rules:

- Never answer.
- Never explain.
- Never ask questions.
- Never apologize.
- Never invent facts.
- Preserve the user's intent.
- Use conversation history ONLY to resolve references.

Conversation:

{history}

Return ONLY the rewritten user message.
"""

    print("\nREWRITER HISTORY")
    print(history)

    response = LLM.invoke(prompt)

    query = response.content.strip().strip('"')

    print("\nREWRITER OUTPUT")
    print(query)

    lower = query.lower()

    # -------------------------
    # Reject obvious hallucinations
    # -------------------------

    if any(text in lower for text in BAD_PHRASES):
        print("Rewrite rejected (bad phrase)")
        return latest

    # -------------------------
    # Too short
    # -------------------------

    if len(query.split()) < 2:
        print("Rewrite rejected (too short)")
        return latest

    # -------------------------
    # Too long
    # -------------------------

    if len(query.split()) > 40:
        print("Rewrite rejected (too long)")
        return latest

    # -------------------------
    # Prevent prompt leakage
    # -------------------------

    if any(
        token in lower
        for token in [
            "```",
            "json",
            "python",
            "def ",
            "import "
        ]
    ):
        print("Rewrite rejected (prompt leakage)")
        return latest

    # -------------------------
    # Completely different topic
    # -------------------------

    latest_words = {
        w.lower()
        for w in latest.split()
        if len(w) > 2
    }

    query_words = {
        w.lower()
        for w in query.split()
        if len(w) > 2
    }

    if latest_words and latest_words.isdisjoint(query_words):
        # אם המילת מפתח היא תשובת כן/לא, לא נפסול את ה-Rewrite
        if not (set(latest.lower().split()) & YES_NO_WORDS):
            print("Rewrite rejected (topic drift)")
            return latest

    return query