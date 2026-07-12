# config.py
import os
from dotenv import load_dotenv
from langchain_core.messages import trim_messages
from langchain.chat_models import init_chat_model
from langchain_openai import OpenAIEmbeddings

# load FAISS index and rebuild if data changed
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing, Check your ..env file.")

# Initialize the model
LLM = init_chat_model("gpt-3.5-turbo", model_provider="openai")
EMBEDDINGS_MODEL = OpenAIEmbeddings(model="text-embedding-3-large")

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

