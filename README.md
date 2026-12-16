# enterprise-rag-mcp-agents

This project is a small internal-company assistant using fictional Nakheel Logistics documents. It combines local RAG retrieval with citations and a Pydantic AI agent that calls tools through a FastMCP stdio server.

## What it does

- Answers questions from fictional company documents with source citations.
- Refuses document questions when the best retrieved chunk is below the similarity threshold.
- Looks up fictional employee leave balances.
- Creates and lists fictional IT tickets.
- Searches company policies through MCP tools.

## Architecture

See [docs/architecture.md](docs/architecture.md).

```text
documents -> chunking -> local embeddings -> ChromaDB -> retriever -> RAG LLM
Pydantic AI agent -> MCP stdio -> policy, leave, and ticket tools
```

## Tech stack

- Python 3.11+
- ChromaDB
- sentence-transformers
- Ollama or OpenAI
- Pydantic, Pydantic AI
- MCP Python SDK / FastMCP
- Streamlit
- pytest

## Setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull llama3.2
```

The first sentence-transformer ingestion downloads `all-MiniLM-L6-v2`. Ollama must be running for the default local provider.

Set `LLM_PROVIDER=ollama` or `LLM_PROVIDER=openai` in `.env`. OpenAI mode requires `OPENAI_API_KEY`.

## Usage

```powershell
python scripts/ingest.py
python scripts/ask.py "What is the remote work policy?"
python scripts/ask.py "How long is the expense submission period?"
python scripts/ask.py "How do I report a lost laptop?"
python -m enterprise_assistant.mcp_server
streamlit run app/streamlit_app.py
```

Run commands from the project root. Use `PYTHONPATH=src` in shells that do not install the package.

For Windows PowerShell, set the package path before CLI use:

```powershell
$env:PYTHONPATH = "src"
```

Example MCP direct calls:

```python
from enterprise_assistant.mcp_server import get_leave_balance, create_it_ticket

print(get_leave_balance("E102"))
print(create_it_ticket("E102", "Laptop", "Laptop will not boot"))
```

More example questions are in [docs/sample_queries.md](docs/sample_queries.md).

### Real example output

Question:

```text
What is the remote work policy?
```

Output:

```text
According to the Nakheel Logistics Remote Work Policy, eligible employees can work remotely up to two days each week, with manager approval based on team coverage and operational needs.

Sources:
- remote_work.md (chunk 0)
- it_security.md (chunk 0)
- onboarding.md (chunk 0)
```

The agent leave-balance check also returned:

```json
{"answer":"E102 has 18 leave days left.","sources":["Nakheel Logistics Employee Database"],"actions_taken":[]}
```

## Tests

```powershell
pytest
```

Tests use fake embeddings and fake LLM objects. They do not download models or make network requests.

## Project structure

```text
enterprise-rag-mcp-agents/
  app/streamlit_app.py
  data/documents/
  docs/
  scripts/
  src/enterprise_assistant/
  tests/
```

## Limitations

- The document set is small and entirely fictional.
- Local models can be slower and less accurate than hosted models.
- This project has no authentication or access control.
- Employee and ticket data is fake and should not be used for real operations.
