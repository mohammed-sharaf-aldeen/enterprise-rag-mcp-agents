from dataclasses import dataclass

from .config import SIMILARITY_THRESHOLD
from .retriever import Retriever

NO_ANSWER = "I could not find this in the company documents"


@dataclass
class RAGAnswer:
    answer: str
    sources: list[str]


class RAGChain:
    def __init__(self, retriever: Retriever, llm, threshold: float = None):
        self.retriever = retriever
        self.llm = llm
        self.threshold = threshold if threshold is not None else SIMILARITY_THRESHOLD

    def answer(self, question: str, top_k: int = 3) -> RAGAnswer:
        chunks = self.retriever.search(question, top_k)
        if not chunks or chunks[0].similarity < self.threshold:
            return RAGAnswer(answer=NO_ANSWER, sources=[])

        context = "\n\n".join(
            f"[source={chunk.source}, chunk={chunk.chunk}] {chunk.text}"
            for chunk in chunks
        )
        system_prompt = (
            "You are an internal company assistant. Answer only from the provided context "
            "and be concise. Cite sources using [source=filename, chunk=N]."
        )
        user_prompt = f"Context:\n{context}\n\nQuestion:\n{question}"
        answer = self.llm.generate(system_prompt, user_prompt)
        sources = list(dict.fromkeys(
            f"{chunk.source} (chunk {chunk.chunk})"
            for chunk in chunks
        ))
        return RAGAnswer(answer=answer, sources=sources)
