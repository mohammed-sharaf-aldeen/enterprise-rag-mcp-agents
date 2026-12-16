from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb

from .config import CHROMA_PERSIST_DIR
from .embeddings import SentenceTransformerEmbeddings


@dataclass
class RetrievedChunk:
    text: str
    source: str
    chunk: int
    similarity: float


class Retriever:
    def __init__(self, persist_dir: Path = None, embedding_function=None):
        persist_dir = persist_dir or CHROMA_PERSIST_DIR
        persist_dir.mkdir(parents=True, exist_ok=True)
        self.embedding_function = embedding_function or SentenceTransformerEmbeddings()
        self.client = chromadb.PersistentClient(path=str(persist_dir))
        self.collection = self.client.get_or_create_collection(
            name="company_documents",
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )

    def search(self, query: str, top_k: int = 3) -> list[RetrievedChunk]:
        if self.collection.count() == 0:
            return []
        result = self.collection.query(
            query_texts=[query],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        chunks = []
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        for text, metadata, distance in zip(documents, metadatas, distances):
            chunks.append(
                RetrievedChunk(
                    text=text,
                    source=metadata["source"],
                    chunk=int(metadata["chunk"]),
                    similarity=1.0 - float(distance),
                )
            )
        return chunks
