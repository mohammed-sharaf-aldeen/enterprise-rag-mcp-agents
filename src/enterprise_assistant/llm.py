from typing import Protocol

from .config import (
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)


class LLM(Protocol):
    def generate(self, system_prompt: str, user_prompt: str) -> str: ...


class OpenAICompatibleLLM:
    def __init__(self, model: str, base_url: str, api_key: str):
        from openai import OpenAI

        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model = model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content or ""


def make_llm(provider: str = None) -> LLM:
    provider = (provider or LLM_PROVIDER).lower()
    if provider == "ollama":
        return OpenAICompatibleLLM(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            api_key="ollama",
        )
    if provider == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        return OpenAICompatibleLLM(
            model=OPENAI_MODEL,
            base_url="https://api.openai.com/v1",
            api_key=OPENAI_API_KEY,
        )
    raise ValueError("LLM_PROVIDER must be 'ollama' or 'openai'")
