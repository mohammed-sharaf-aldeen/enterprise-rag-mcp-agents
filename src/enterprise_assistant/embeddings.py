from typing import Protocol


class EmbeddingFunction(Protocol):
    def encode(self, sentences: list[str], convert_to_numpy: bool = True):
        ...


class SentenceTransformerEmbeddings:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)

    def encode(self, sentences: list[str], convert_to_numpy: bool = True):
        return self.model.encode(sentences, convert_to_numpy=convert_to_numpy)

    @staticmethod
    def name():
        return "sentence_transformer"

    @staticmethod
    def build_from_config(config):
        return SentenceTransformerEmbeddings(config.get("model_name", "all-MiniLM-L6-v2"))

    def get_config(self):
        return {"model_name": "all-MiniLM-L6-v2"}

    def embed_query(self, input):
        return self.encode(list(input), convert_to_numpy=True)

    def embed_documents(self, input):
        return self.encode(list(input), convert_to_numpy=True)

    def __call__(self, input):
        return self.encode(list(input), convert_to_numpy=True)
