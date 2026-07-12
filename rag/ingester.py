# import os
# import shutil  # לסיוע במחיקת אינדקס ישן
# from langchain_community.vectorstores import FAISS
# from config import EMBEDDINGS_MODEL, PDF_DATA_PATH
# from build_index import build_index
#
# INDEX_PATH = "faiss_index"
# _vector_store = None
#
#
# def get_latest_data_mtime():
#     latest = 0
#     # בודקים רק סיומות רלוונטיות כדי לא להתרענן בגלל קבצי מערכת
#     relevant_extensions = ('.pdf', '.docx', '.txt')
#     for root, _, files in os.walk(PDF_DATA_PATH):
#         for f in files:
#             if f.endswith(relevant_extensions):
#                 path = os.path.join(root, f)
#                 latest = max(latest, os.path.getmtime(path))
#     return latest
#
#
# def get_index_mtime():
#     if not os.path.exists(INDEX_PATH):
#         return 0
#
#     # קובץ ה-index.faiss הוא האינדיקטור הכי טוב לסיום הכתיבה
#     index_file = os.path.join(INDEX_PATH, "index.faiss")
#     if os.path.exists(index_file):
#         return os.path.getmtime(index_file)
#
#     # אם התיקייה קיימת אבל הקובץ לא, נבדוק את הקובץ הכי חדש בתיקייה
#     files = [os.path.join(INDEX_PATH, f) for f in os.listdir(INDEX_PATH)]
#     return max([os.path.getmtime(f) for f in files]) if files else 0
#
#
# def should_rebuild():
#     data_time = get_latest_data_mtime()
#     index_time = get_index_mtime()
#
#     # אם אין אינדקס בכלל - חייבים לבנות
#     if index_time == 0:
#         return True
#
#     print(f"📊 Data modified: {data_time}, Index modified: {index_time}")
#     return data_time > index_time
#
#
# def get_vector_store():
#     global _vector_store
#
#     if should_rebuild():
#         print("🔄 Changes detected! Rebuilding index...")
#
#         # בנייה מחדש של האינדקס (מומלץ ש-build_index יכתוב לתיקייה זמנית ואז יחליף)
#         build_index()
#
#         # איפוס המשתנה בזיכרון כדי לאלץ טעינה מהדיסק
#         _vector_store = None
#
#     if _vector_store is None:
#         print("⚡ Loading FAISS index into memory...")
#         _vector_store = FAISS.load_local(
#             INDEX_PATH,
#             EMBEDDINGS_MODEL,
#             allow_dangerous_deserialization=True
#         )
#
#     return _vector_store
#INGESTER
import os
import shutil
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import EMBEDDINGS_MODEL, PDF_DATA_PATH

INDEX_PATH = "faiss_index"


def build_index():
    print("🟢 BUILDING INDEX...")

    if os.path.exists(INDEX_PATH):
        shutil.rmtree(INDEX_PATH)

    loader = DirectoryLoader(
        PDF_DATA_PATH,
        glob="**/*.pdf",
        loader_cls=PyPDFLoader
    )

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(docs)

    vector_store = FAISS.from_documents(
        chunks,
        EMBEDDINGS_MODEL
    )

    vector_store.save_local(INDEX_PATH)

    print("✅ INDEX BUILT AND SAVED")