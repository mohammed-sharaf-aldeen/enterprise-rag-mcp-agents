from enterprise_assistant.ingestion import ingest_documents


if __name__ == "__main__":
    count = ingest_documents()
    print(f"Ingested {count} chunks")
