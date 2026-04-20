from langchain_community.vectorstores import FAISS

from app.config import get_settings
from app.rag.embeddings import build_embeddings
from app.rag.indexer import index_knowledge_base


def load_vectorstore() -> FAISS:
    settings = get_settings()
    if not settings.vectorstore_dir.exists():
        index_knowledge_base()

    return FAISS.load_local(
        str(settings.vectorstore_dir),
        build_embeddings(),
        allow_dangerous_deserialization=True,
    )
