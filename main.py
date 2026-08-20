
from src.ingestion import (
    build_vectorstore
)

from src.graph import (
    build_graph
)

from src.config import (
    tracing_status
)

QUESTION = "What certification information is available?"

OLLAMA_HELP = """
Could not reach Ollama.

This project needs Ollama running on your computer. Please check:

  1. Ollama is installed        -> https://ollama.com/download
  2. Ollama is running          -> open the Ollama app
  3. The models are downloaded  -> ollama pull llama3.2
                                   ollama pull nomic-embed-text
"""


def main():

    print("=" * 60)
    print("ENTERPRISE KNOWLEDGE ASSISTANT")
    print("=" * 60)

    # Observability: traces are sent to LangSmith when it is switched on.
    print(tracing_status())

    try:
        # Step 1 - read the PDFs and build the vector database
        build_vectorstore()

        # Step 2 - build the LangGraph workflow
        graph = build_graph()

        # Step 3 - run it
        print("\n" + "=" * 60)
        print("GRAPH EXECUTION")
        print("=" * 60)

        result = graph.invoke(
            {
                "question": QUESTION
            }
        )

    except ConnectionError:
        # Ollama is not installed or not running.
        print(OLLAMA_HELP)
        return

    except ValueError as error:
        # The input guardrail blocked the question.
        print(f"\nThe question was not allowed: {error}")
        return

    # Step 4 - show the results
    print("\n" + "=" * 60)
    print("FINAL OUTPUT")
    print("=" * 60)

    print(f"\nQUESTION:\n{result['question']}")

    print(f"\nANSWER:\n{result['answer']}")

    print("\n" + "=" * 60)
    print("RAGAS EVALUATION")
    print("=" * 60)

    print(f"\nFaithfulness    : {result['faithfulness']:.2f}")
    print(f"Answer Relevancy: {result['answer_relevancy']:.2f}")

    print(f"\nInterpretation:\n{result['interpretation']}")


if __name__ == "__main__":
    main()
