from langchain_huggingface import HuggingFaceEmbeddings

from app.config import get_settings


def build_embeddings() -> HuggingFaceEmbeddings:
    settings = get_settings()
    return HuggingFaceEmbeddings(
        model_name=settings.embeddings_model,
        encode_kwargs={"normalize_embeddings": True},
    )
