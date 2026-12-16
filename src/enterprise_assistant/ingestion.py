from pathlib import Path

import chromadb

from .chunking import chunk_text
from .config import CHROMA_PERSIST_DIR, DATA_DIR
from .embeddings import SentenceTransformerEmbeddings


def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        return "\n\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8")


def ingest_documents(
    documents_dir: Path = None,
    persist_dir: Path = None,
    embedding_function=None,
) -> int:
    documents_dir = documents_dir or DATA_DIR / "documents"
    persist_dir = persist_dir or CHROMA_PERSIST_DIR
    persist_dir.mkdir(parents=True, exist_ok=True)

    embedding_function = embedding_function or SentenceTransformerEmbeddings()
    client = chromadb.PersistentClient(path=str(persist_dir))
    collection = client.get_or_create_collection(
        name="company_documents",
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"},
    )
    if collection.count() > 0:
        existing = collection.get()
        collection.delete(ids=existing["ids"])

    ids, texts, metadatas = [], [], []
    for path in sorted(documents_dir.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".pdf"}:
            continue
        for chunk in chunk_text(read_document(path)):
            ids.append(f"{path.name}-{chunk.chunk_index}")
            texts.append(chunk.text)
            metadatas.append({"source": path.name, "chunk": chunk.chunk_index})

    if texts:
        collection.add(ids=ids, documents=texts, metadatas=metadatas)
    return len(texts)
