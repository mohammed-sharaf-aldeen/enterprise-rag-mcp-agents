# Architecture

```text
data/documents (*.md, *.txt, *.pdf)
        |
        v
chunking.py -- 500-character chunks, 80-character overlap
        |
        v
sentence-transformers (all-MiniLM-L6-v2)
        |
        v
ChromaDB persistent collection in chroma_db/
        |
        v
Retriever -> RAG prompt -> Ollama or OpenAI -> cited answer

Pydantic AI agent
        |
        | stdio MCP toolset
        v
FastMCP server
  |-- search_policies
  |-- get_leave_balance
  |-- create_it_ticket
  `-- list_my_tickets
        |
        v
data/employees.json and data/tickets.json
```
