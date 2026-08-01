# config.py
import os
from dotenv import load_dotenv
from langchain_core.messages import trim_messages
from providers.llm_factory import get_llm
from providers.embedding_factory import get_embeddings

# load FAISS index and rebuild if data changed
load_dotenv()

LLM = get_llm()

EMBEDDINGS_MODEL = get_embeddings()

trimmer = trim_messages(
    max_tokens=500,
    strategy="last",
    token_counter=LLM,
    include_system=True,
    allow_partial=False,
    start_on="human",
)

project_dir = './'
PDF_DATA_PATH = project_dir + "Data/Rag/"

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

MAX_TOKENS_TRIMMER = 2000
TRIMMER_START_ON = "human"
TRIMMER_STRATEGY = "last"
TRIMMER_INCLUDE_SYSTEM = True
TRIMMER_ALLOW_PARTIAL = False

