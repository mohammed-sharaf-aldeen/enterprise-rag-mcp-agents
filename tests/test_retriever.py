from enterprise_assistant.ingestion import ingest_documents
from enterprise_assistant.retriever import Retriever


class FakeEmbeddings:
    @staticmethod
    def name():
        return "fake"

    @staticmethod
    def build_from_config(config):
        return FakeEmbeddings()

    def get_config(self):
        return {}

    def __init__(self):
        pass

    def embed_query(self, input):
        return self(input)

    def embed_documents(self, input):
        return self(input)

    def __call__(self, input):
        return [[1.0, 0.0] if "remote" in str(text).lower() else [0.0, 1.0] for text in input]


def test_retriever_fake_embeddings(tmp_path):
    documents = tmp_path / "documents"
    documents.mkdir()
    (documents / "remote.txt").write_text(
        "Eligible employees may work remotely up to two days per week.",
        encoding="utf-8",
    )
    persist_dir = tmp_path / "chroma"
    ingest_documents(documents, persist_dir, FakeEmbeddings())
    retriever = Retriever(persist_dir, FakeEmbeddings())
    results = retriever.search("remote work", top_k=1)
    assert results
    assert results[0].source == "remote.txt"
    assert results[0].chunk == 0
