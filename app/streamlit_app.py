import sys
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import chromadb
import streamlit as st

from enterprise_assistant.config import (
    CHROMA_PERSIST_DIR,
    LLM_PROVIDER,
    OLLAMA_MODEL,
    OPENAI_MODEL,
)
from enterprise_assistant.ingestion import ingest_documents
from enterprise_assistant.llm import make_llm
from enterprise_assistant.rag import RAGChain
from enterprise_assistant.retriever import Retriever


st.set_page_config(page_title="Nakheel Logistics Assistant", layout="wide")
st.title("Nakheel Logistics Assistant")

with st.sidebar:
    provider = st.selectbox("Provider", ["ollama", "openai"], index=0 if LLM_PROVIDER == "ollama" else 1)
    model = st.text_input("Model", OLLAMA_MODEL if provider == "ollama" else OPENAI_MODEL)
    if st.button("Ingest documents"):
        with st.spinner("Ingesting documents..."):
            st.session_state.indexed_chunks = ingest_documents()
            st.success(f"Ingested {st.session_state.indexed_chunks} chunks")

    try:
        client = chromadb.PersistentClient(path=str(CHROMA_PERSIST_DIR))
        collection = client.get_or_create_collection("company_documents")
        chunk_count = collection.count()
    except Exception:
        chunk_count = 0
    st.caption(f"Indexed chunks: {chunk_count}")

documents_tab, agent_tab = st.tabs(["Ask documents", "Assistant agent"])

with documents_tab:
    if "document_messages" not in st.session_state:
        st.session_state.document_messages = []
    for message in st.session_state.document_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("Sources"):
                    for source in message["sources"]:
                        st.write(source)

    question = st.chat_input("Ask about a company policy")
    if question:
        st.session_state.document_messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                result = RAGChain(Retriever(), make_llm(provider)).answer(question)
                st.markdown(result.answer)
                if result.sources:
                    with st.expander("Sources"):
                        for source in result.sources:
                            st.write(source)
                st.session_state.document_messages.append(
                    {"role": "assistant", "content": result.answer, "sources": result.sources}
                )
            except Exception as exc:
                st.error(str(exc))

with agent_tab:
    agent_question = st.chat_input("Ask the assistant agent", key="agent_chat")
    if agent_question:
        with st.chat_message("user"):
            st.markdown(agent_question)
        with st.chat_message("assistant"):
            try:
                from enterprise_assistant.agent import create_agent, create_model

                agent = create_agent(create_model(provider, model))
                result = asyncio.run(agent.run(agent_question))
                st.markdown(result.output.answer)
                if result.output.sources:
                    with st.expander("Sources"):
                        for source in result.output.sources:
                            st.write(source)
                if result.output.actions_taken:
                    with st.expander("Actions taken"):
                        for action in result.output.actions_taken:
                            st.write(action)
                tool_messages = [
                    message for message in result.all_messages()
                    if getattr(message, "kind", "") == "tool_call"
                ]
                if tool_messages:
                    with st.expander("Tool calls"):
                        for message in tool_messages:
                            st.write(str(message))
            except Exception as exc:
                st.error(str(exc))
