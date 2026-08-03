#QUERY
from config import LLM

def rewrite_with_context(messages):
    latest = messages[-1].content.strip()

    history = "\n".join(
        f"{m.type}: {m.content}"
        for m in messages[-6:]
    )

    prompt = f"""
    You are a Query Rewriter for a Retrieval-Augmented Generation (RAG) system.

    Your ONLY job is to rewrite the LAST user message into a standalone user question.

    The rewritten text should be exactly what the user would have typed if there had been no previous conversation.

    IMPORTANT:

    This is NOT a chatbot.
    This is NOT a support assistant.
    This is NOT a search optimizer.

    You are ONLY rewriting text.

    Rules:

    1. Rewrite ONLY the latest user message.

    2. NEVER answer the user.

    3. NEVER ask the user a question.

    4. NEVER explain anything.

    5. NEVER apologize.

    6. NEVER refuse the task.

    7. NEVER say:
       - I don't know
       - I don't have enough information
       - Please clarify
       - Please rephrase
       - Can you provide more details
       - Would you like...
       - I'm sorry

    8. NEVER summarize the conversation.

    9. NEVER optimize for retrieval or search.

    10. NEVER change the user's intent.

    11. NEVER replace important words with synonyms unless needed to resolve references.

    12. Use previous conversation ONLY to resolve references such as:
        - it
        - this
        - that
        - them
        - there
        - the latest one
        - this issue
        - that problem

    13. If the latest message already stands on its own,
        return it unchanged.

    14. Return ONLY the rewritten user message.

    Examples

    Conversation

    User:
    I forgot my password.

    Output:
    I forgot my password.

    ------------------------

    Conversation

    User:
    There is a mistake in my invoice.

    Output:
    There is a mistake in my invoice.

    ------------------------

    Conversation

    User:
    There is a mistake in my invoice.

    Assistant:
    What is wrong?

    User:
    The amount is higher than before.

    Output:
    There is a mistake in my invoice. The amount is higher than before.

    ------------------------

    Conversation

    User:
    There is a mistake in my invoice.

    Assistant:
    Contact the Finance Department.

    User:
    How do I reach them?

    Output:
    How do I reach the Finance Department?

    ------------------------

    Conversation

    User:
    There is a mistake in my invoice.

    Assistant:
    Contact the Finance Department.

    User:
    What is the phone number?

    Output:
    What is the phone number of the Finance Department?

    ------------------------

    Conversation

    User:
    Invoice.

    Assistant:
    Which invoice?

    User:
    The latest one.

    Output:
    The latest invoice.

    ------------------------

    Conversation

    User:
    My device doesn't work.

    Assistant:
    What exactly?

    User:
    It won't turn on.

    Output:
    My device won't turn on.

    ------------------------

    Conversation

    User:
    I forgot my password.

    Assistant:
    Use the Forgot Password option.

    User:
    There is a mistake in my invoice.

    Output:
    There is a mistake in my invoice.

    Conversation:

    {history}

    Return ONLY the rewritten user message.
    """
    print("\nHISTORY SENT TO REWRITER")
    print(history)

    response = LLM.invoke(prompt)
    query = response.content.strip()

    print("\nQUERY RETURNED")
    print(query)

    lower = query.lower()

    bad_phrases = [
        "i don't have enough information",
        "not enough information",
        "please rephrase",
        "could you clarify",
        "can you clarify",
        "i'm sorry",
        "sorry",
        "as an ai",
        "how can i help",
        "i cannot",
        "i can't",
        "would you like"
    ]

    if (
        len(query.split()) < 2
        or any(text in lower for text in bad_phrases)
    ):
        print("Invalid rewritten query -> fallback to latest message")
        return latest

    return query
