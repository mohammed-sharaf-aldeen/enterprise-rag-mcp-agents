from pathlib import Path
from pydantic import BaseModel, Field


class AssistantReply(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    actions_taken: list[str] = Field(default_factory=list)


def create_model(provider: str = "ollama", model_name: str = "llama3.2"):
    from pydantic_ai.models.openai import OpenAIModel
    from pydantic_ai.providers.openai import OpenAIProvider

    if provider == "ollama":
        provider_config = OpenAIProvider(
            base_url="http://localhost:11434/v1",
            api_key="ollama",
        )
    else:
        provider_config = OpenAIProvider()
    return OpenAIModel(model_name, provider=provider_config)


def create_agent(model):
    from pydantic_ai import Agent
    from pydantic_ai.mcp import MCPServerStdio
    import os
    import sys

    server_path = Path(__file__).with_name("mcp_server.py")
    root = server_path.parents[2]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root / "src")
    toolset = MCPServerStdio(
        command=sys.executable,
        args=["-m", "enterprise_assistant.mcp_server"],
        cwd=str(root),
        env=env,
    )

    return Agent(
        model,
        output_type=AssistantReply,
        toolsets=[toolset],
        system_prompt=(
            "You are an internal Nakheel Logistics assistant. Use tools for employee facts, "
            "ticket data, and company policy facts. Never invent balances or ticket ids. "
            "If an employee id is missing, ask the user for it. "
            "Return only a valid JSON object with keys answer, sources, and actions_taken."
        ),
    )
