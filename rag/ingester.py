#INGESTER
import os
import shutil
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import (
    EMBEDDINGS_MODEL,
    PDF_DATA_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

INDEX_PATH = "faiss_index"


def build_index():
    print("🟢 BUILDING INDEX...")

    if os.path.exists(INDEX_PATH):
        shutil.rmtree(INDEX_PATH)

    pdf_loader = DirectoryLoader(
        PDF_DATA_PATH,
        glob="**/*.pdf",
        loader_cls=PyPDFLoader
    )

    txt_loader = DirectoryLoader(
        PDF_DATA_PATH,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={
            "encoding": "utf-8"
        }
    )

    docs = (
            pdf_loader.load()
            +
            txt_loader.load()
    )
    print(f"📄 Loaded documents: {len(docs)}")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(docs)
    print(f"✂️ Created chunks: {len(chunks)}")
    vector_store = FAISS.from_documents(
        chunks,
        EMBEDDINGS_MODEL
    )

    vector_store.save_local(INDEX_PATH)

    print("✅ INDEX BUILT AND SAVED")