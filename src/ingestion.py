
import shutil
import os

from langchain_community.document_loaders import (
    PyPDFDirectoryLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_chroma import Chroma

from src.config import (
    KB_PATH,
    KB_PATH_STR,
    CHROMA_DB_PATH,
    CHROMA_DB_PATH_STR,
    embeddings
)


def build_vectorstore():

    print("\n===== BUILDING VECTOR STORE =====")

    # Stop early with a clear message instead of a confusing error later.
    pdf_files = list(KB_PATH.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {KB_PATH_STR}. "
            "Put at least one PDF in the kb folder and run again."
        )

    loader = PyPDFDirectoryLoader(
        KB_PATH_STR
    )

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(docs)

    if not chunks:
        raise ValueError(
            "The PDFs were loaded but no text could be read from them."
        )

    # Delete the old database so we do not add the same chunks twice.
    if os.path.exists(CHROMA_DB_PATH):
        shutil.rmtree(CHROMA_DB_PATH)

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_PATH_STR
    )

    print(
        f"{len(chunks)} chunks indexed"
    )
