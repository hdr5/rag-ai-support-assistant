from langchain_core.messages import AIMessage

from config import LLM
from rag.prompts import RAG_PROMPT
from rag.query import rewrite_with_context
from rag.retriever import retrieve_docs

def should_rewrite(query: str):

    query = query.lower()

    reference_words = {
        "it",
        "them",
        "this",
        "that",
        "those",
        "these",
        "latest",
        "one",
        "ones"
    }

    words = set(query.split())

    return bool(words & reference_words)

def handle_rag(state: dict) -> dict:

    messages = state["messages"]
    latest = messages[-1].content.strip()

    if should_rewrite(latest):
        query = rewrite_with_context(messages)
    else:
        query = latest

    docs = retrieve_docs(query)

    if not docs:

        return {
            **state,
            "conversation_mode": "normal",
            "clarification_attempts": 0,
            "messages": state["messages"] + [
                AIMessage(
                    content="This question is not related to the available documentation."
                )
            ]
        }

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    prompt = RAG_PROMPT.invoke(
        {
            "messages": messages,
            "context": context,
            "conversation_mode": state.get(
                "conversation_mode",
                "normal"
            )
        }
    )

    response = LLM.invoke(prompt)

    return {
        **state,
        "conversation_mode": "normal",
        "clarification_attempts": 0,
        "messages": state["messages"] + [
            AIMessage(
                content=response.content
            )
        ]
    }