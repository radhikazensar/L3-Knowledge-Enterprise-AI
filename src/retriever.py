
from langchain_chroma import Chroma

from src.config import (
    embeddings,
    CHROMA_DB_PATH_STR
)

from mcp_integration.mcp_client import (
    get_document_details
)


def retriever_agent(state):

    print("\n===== RETRIEVER AGENT =====")

    # ----- MCP call -----
    details = get_document_details()

    print(f"MCP found {details['count']} file(s): {details['documents']}")

    # ----- Chroma search -----
    db = Chroma(
        persist_directory=CHROMA_DB_PATH_STR,
        embedding_function=embeddings
    )

    docs = db.similarity_search(
        state["question"],
        k=4
    )

    contexts = [
        doc.page_content
        for doc in docs
    ]

    print(f"Retrieved {len(contexts)} chunks")

    if not contexts:
        print("WARNING: nothing was retrieved.")

    return {
        "retrieved_files": details["documents"],
        "document_count": details["count"],
        "contexts": contexts
    }
