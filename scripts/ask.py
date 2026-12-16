import argparse

from enterprise_assistant.llm import make_llm
from enterprise_assistant.rag import RAGChain
from enterprise_assistant.retriever import Retriever


def main():
    parser = argparse.ArgumentParser(description="Ask a company document question")
    parser.add_argument("question", nargs="+")
    args = parser.parse_args()
    question = " ".join(args.question)

    result = RAGChain(Retriever(), make_llm()).answer(question)
    print(result.answer)
    if result.sources:
        print("\nSources:")
        for source in result.sources:
            print(f"- {source}")


if __name__ == "__main__":
    main()
