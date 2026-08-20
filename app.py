

import streamlit as st

from src.ingestion import build_vectorstore
from src.graph import build_graph
from src.config import tracing_status

OLLAMA_HELP = """
**Could not reach Ollama.**

This project needs Ollama running on your computer:

1. Install it from https://ollama.com/download
2. Open the Ollama app
3. Download the models:
   `ollama pull llama3.2` and `ollama pull nomic-embed-text`
"""


# Streamlit runs this whole file again on every click.
# @st.cache_resource makes the slow set-up happen only once.
@st.cache_resource
def setup():
    build_vectorstore()
    return build_graph()


st.title("Enterprise Knowledge Assistant")

st.caption(tracing_status())

question = st.text_input(
    "Ask a question about the documents in the kb folder",
    "What certification information is available?"
)

if st.button("Ask"):

    try:
        graph = setup()

        with st.spinner("Thinking... the RAGAS scoring step is slow, "
                        "please wait a few minutes."):

            result = graph.invoke({"question": question})

    except ConnectionError:
        st.error(OLLAMA_HELP)
        st.stop()

    except ValueError as error:
        st.warning(f"The question was not allowed: {error}")
        st.stop()

    # ----- the answer -----
    st.subheader("Answer")
    st.write(result["answer"])

    # ----- the RAGAS scores -----
    st.subheader("RAGAS Evaluation")

    left, right = st.columns(2)
    left.metric("Faithfulness", f"{result['faithfulness']:.2f}")
    right.metric("Answer Relevancy", f"{result['answer_relevancy']:.2f}")

    st.write(result["interpretation"])

    # ----- where the answer came from -----
    st.subheader("Sources")

    st.write(f"MCP found {result['document_count']} file(s):")

    for name in result["retrieved_files"]:
        st.write(f"- {name}")

    with st.expander(f"Show the {len(result['contexts'])} chunks used"):
        for i, chunk in enumerate(result["contexts"], start=1):
            st.markdown(f"**Chunk {i}**")
            st.text(chunk)
