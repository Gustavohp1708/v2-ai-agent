from pathlib import Path

from langchain_community.vectorstores import FAISS

from app.config import get_settings
from app.rag.embeddings import build_embeddings
from app.rag.indexer import index_knowledge_base


def _latest_docs_mtime(docs_dir: Path) -> float:
    mtimes = []
    for pattern in ("*.md", "*.pdf"):
        for path in docs_dir.rglob(pattern):
            if path.is_file():
                try:
                    mtimes.append(path.stat().st_mtime)
                except OSError:
                    continue
    return max(mtimes) if mtimes else 0.0


def _index_is_stale(vectorstore_dir: Path, docs_dir: Path) -> bool:
    if not vectorstore_dir.exists():
        return True

    store_mtimes = []
    for path in vectorstore_dir.iterdir():
        if path.is_file():
            try:
                store_mtimes.append(path.stat().st_mtime)
            except OSError:
                continue

    if not store_mtimes:
        return True

    latest_index_mtime = max(store_mtimes)
    latest_doc_mtime = _latest_docs_mtime(docs_dir)
    return latest_doc_mtime > latest_index_mtime


def load_vectorstore() -> FAISS:
    settings = get_settings()
    if _index_is_stale(settings.vectorstore_dir, settings.docs_dir):
        index_knowledge_base()

    return FAISS.load_local(
        str(settings.vectorstore_dir),
        build_embeddings(),
        allow_dangerous_deserialization=True,
    )
