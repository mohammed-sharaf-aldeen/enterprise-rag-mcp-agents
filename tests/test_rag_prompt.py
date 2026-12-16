from enterprise_assistant.rag import NO_ANSWER, RAGChain
from enterprise_assistant.retriever import RetrievedChunk


class FakeRetriever:
    def __init__(self, chunks):
        self.chunks = chunks

    def search(self, query, top_k=3):
        return self.chunks


class FakeLLM:
    def __init__(self):
        self.system_prompt = ""
        self.user_prompt = ""

    def generate(self, system_prompt, user_prompt):
        self.system_prompt = system_prompt
        self.user_prompt = user_prompt
        return "Remote work is allowed up to two days per week [source=remote_work.md, chunk=0]"


def test_rag_answer_contains_context_and_citation():
    llm = FakeLLM()
    chunks = [
        RetrievedChunk(
            text="Eligible employees may work remotely up to two days per week.",
            source="remote_work.md",
            chunk=0,
            similarity=0.8,
        )
    ]
    result = RAGChain(FakeRetriever(chunks), llm, threshold=0.35).answer("remote work")
    assert "two days" in result.answer
    assert result.sources == ["remote_work.md (chunk 0)"]
    assert "remote_work.md" in llm.user_prompt
    assert "answer only" in llm.system_prompt.lower()


def test_rag_refuses_below_threshold():
    llm = FakeLLM()
    chunk = RetrievedChunk("unrelated", "other.md", 0, 0.20)
    result = RAGChain(FakeRetriever([chunk]), llm, threshold=0.35).answer("quantum physics")
    assert result.answer == NO_ANSWER
    assert result.sources == []
