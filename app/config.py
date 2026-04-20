import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    base_dir: Path
    docs_dir: Path
    vectorstore_dir: Path
    openai_model: str
    openai_temperature: float
    embeddings_model: str


def get_settings() -> Settings:
    load_dotenv()
    base_dir = Path(__file__).resolve().parent.parent
    model = os.getenv("OPENAI_MODEL", "").strip()
    if not model:
        raise ValueError("Defina OPENAI_MODEL no seu arquivo .env.")

    return Settings(
        base_dir=base_dir,
        docs_dir=base_dir / "docs",
        vectorstore_dir=base_dir / "vectorstore",
        openai_model=model,
        openai_temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.45")),
        embeddings_model=os.getenv("EMBEDDINGS_MODEL", "intfloat/multilingual-e5-small"),
    )
