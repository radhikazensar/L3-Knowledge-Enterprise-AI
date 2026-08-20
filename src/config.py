
import os
from pathlib import Path

from langchain_ollama import (
    ChatOllama,
    OllamaEmbeddings
)

from langsmith.utils import tracing_is_enabled

BASE_DIR = Path(__file__).resolve().parent.parent

KB_PATH = BASE_DIR / "kb"
CHROMA_DB_PATH = BASE_DIR / "chroma_db"

# Chroma and PyPDFDirectoryLoader need plain strings, not Path objects.
KB_PATH_STR = str(KB_PATH)
CHROMA_DB_PATH_STR = str(CHROMA_DB_PATH)

# ---------------------------------------------------------------
# LangSmith tracing (observability)
#
# The API key is NEVER written in the code. Set it in your terminal
# before running. Windows PowerShell:
#
#   $env:LANGSMITH_TRACING = "true"
#   $env:LANGSMITH_API_KEY = "your-key-here"
#
# See the README, section 8.
# ---------------------------------------------------------------

# Give the traces a clear name in the LangSmith dashboard.
os.environ.setdefault(
    "LANGCHAIN_PROJECT",
    "enterprise-knowledge-assistant"
)


def tracing_status():
    """Return a short message saying whether tracing is switched on."""

    if tracing_is_enabled():
        project = os.environ["LANGCHAIN_PROJECT"]
        return f"LangSmith tracing is ON (project: {project})"

    return (
        "LangSmith tracing is OFF. "
        "Set LANGSMITH_TRACING and LANGSMITH_API_KEY to turn it on."
    )


# ---------------------------------------------------------------
# The models. Download them once with:
#   ollama pull llama3.2
#   ollama pull nomic-embed-text
# ---------------------------------------------------------------
CHAT_MODEL = "llama3.2"
EMBEDDING_MODEL = "nomic-embed-text"

llm = ChatOllama(
    model=CHAT_MODEL,
    temperature=0
)

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL
)
