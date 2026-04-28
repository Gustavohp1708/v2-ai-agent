from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings
from app.rag.embeddings import build_embeddings


def _load_file(path: Path) -> list:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        loaded = PyPDFLoader(str(path)).load()
    elif suffix == ".md":
        loaded = TextLoader(str(path), encoding="utf-8").load()
    else:
        return []

    for doc in loaded:
        doc.metadata["filename"] = path.name
        doc.metadata["source"] = str(path)
    return loaded


def index_knowledge_base() -> None:
    settings = get_settings()
    docs: list = []
    seen: set[Path] = set()

    for pattern in ("*.pdf", "*.md"):
        for path in settings.docs_dir.rglob(pattern):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            docs.extend(_load_file(resolved))

    if not docs:
        raise FileNotFoundError(
            f"Nenhum PDF ou Markdown (*.md) encontrado em '{settings.docs_dir}'. "
            "Coloque sua base de conhecimento nessa pasta."
        )

    splitter = RecursiveCharacterTextSplitter(
    chunk_size=450,
    chunk_overlap=60,
    separators=[
        "\n---",           
        "\n\n",            
        "\n",              
        " "                
    ]
)  
    chunks = splitter.split_documents(docs)

    vector_store = FAISS.from_documents(chunks, build_embeddings())
    vector_store.save_local(str(settings.vectorstore_dir))
    print(f"Indexados {len(chunks)} chunks em '{settings.vectorstore_dir}'.")
