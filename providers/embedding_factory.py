import os

from langchain_openai import OpenAIEmbeddings
from langchain_ollama import OllamaEmbeddings


def get_embeddings():

    provider = os.getenv(
        "EMBEDDING_PROVIDER",
        "ollama"
    )

    openai_key = os.getenv(
        "OPENAI_API_KEY"
    )

    if provider == "openai" and not openai_key:
        raise ValueError(
            "OPENAI_API_KEY required for OpenAI embeddings"
        )

    if provider == "openai" and openai_key:

        return OpenAIEmbeddings(
            model="text-embedding-3-large"
        )


    return OllamaEmbeddings(
        model=os.getenv(
            "OLLAMA_EMBEDDING_MODEL",
            "embeddinggemma"
        )
    )