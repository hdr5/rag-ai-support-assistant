#RETRIVER
from langchain_community.vectorstores import FAISS
from config import EMBEDDINGS_MODEL
from rag.ingester import build_index
import os

INDEX_PATH = "faiss_index"
_vector_store = None


def get_vector_store():
    global _vector_store

    if _vector_store:
        return _vector_store

    if not os.path.exists(INDEX_PATH):
        build_index()

    _vector_store = FAISS.load_local(
        INDEX_PATH,
        EMBEDDINGS_MODEL,
        allow_dangerous_deserialization=os.getenv(
            "ALLOW_FAISS_PICKLE",
            "false"
        ) == "true"
    )

    return _vector_store


def retrieve_docs(query: str, k: int = 5):
    vs = get_vector_store()
    return vs.similarity_search(query, k=k)