![Enterprise RAG & MCP Agents](docs/social-preview.png)

# Enterprise RAG & MCP Agents

A Python portfolio project demonstrating a local-first enterprise knowledge assistant built with grounded RAG, MCP tools, Pydantic AI agents, and a Streamlit interface.

## Overview

The system indexes fictional Nakheel Logistics policy documents into ChromaDB, retrieves relevant chunks by cosine similarity, and generates concise answers with source citations. A separate Pydantic AI agent uses a FastMCP stdio server to search policies, look up employee leave balances, create IT tickets, and list employee tickets.

## Business Problem

Internal teams often need fast answers across policies, employee records, and operational workflows. This project shows how to combine retrieval-grounded answers with controlled tool actions so the assistant can answer from approved documents without inventing facts.

## Embedded Architecture Diagram

![Enterprise RAG and MCP architecture](docs/architecture.png)

## Key Features

- **Grounded RAG:** Markdown, text, and PDF ingestion with 500-character chunks, 80-character overlap, and persistent ChromaDB storage.
- **Similarity guard:** Answers are refused when the top retrieved chunk falls below the configured threshold.
- **Citations:** Responses include source filenames and chunk indexes.
- **MCP toolset:** `search_policies`, `get_leave_balance`, `create_it_ticket`, and `list_my_tickets`.
- **Agent orchestration:** Pydantic AI produces structured answers and invokes MCP tools through stdio.
- **Two interfaces:** CLI document Q&A and a Streamlit workspace with document chat and agent chat.
- **Flexible LLM providers:** Ollama for local use or OpenAI for hosted inference.

## Tech Stack

| Area | Technologies |
|---|---|
| Language | Python 3.11+ |
| Retrieval | sentence-transformers (`all-MiniLM-L6-v2`), ChromaDB, cosine similarity |
| LLMs | Ollama, OpenAI-compatible API |
| Agents & tools | Pydantic AI, MCP Python SDK, FastMCP |
| Interface | Streamlit |
| Validation | pytest, Pydantic |

## How to Run Locally

Prerequisites: Python 3.11+, and Ollama running locally for the default configuration.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env

ollama pull llama3.2
$env:PYTHONPATH = "src"

python scripts\ingest.py
python scripts\ask.py "What is the remote work policy?"
streamlit run app\streamlit_app.py
```

The first ingestion downloads `all-MiniLM-L6-v2`. For OpenAI, set `LLM_PROVIDER=openai`, `OPENAI_MODEL=gpt-4o-mini`, and `OPENAI_API_KEY` in `.env`.

To run the MCP server directly:

```powershell
python -m enterprise_assistant.mcp_server
```

Run tests with:

```powershell
pytest
```
