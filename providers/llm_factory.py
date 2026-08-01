import os

from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama


def get_llm():

    provider = os.getenv(
        "LLM_PROVIDER",
        "ollama"
    )

    openai_key = os.getenv(
        "OPENAI_API_KEY"
    )


    if provider == "openai":
        if not openai_key:
            raise ValueError("OPENAI_API_KEY is missing")

        return ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.2
        )


    return ChatOllama(
        model=os.getenv(
            "OLLAMA_MODEL",
            "llama3.2"
        ),
        temperature=0.2
    )