# Enterprise Knowledge Assistant

Built with LangGraph, RAG, RAGAS and MCP.

You ask a question, the assistant searches the PDF documents in the `kb/`
folder, writes an answer using only what it found, and then scores that
answer with RAGAS.


## 1. Architecture Overview

                 QUESTION
                     |
                     v
          +----------------------+
          |   Input Guardrail    |   blocks unsafe questions
          +----------------------+
                     |
                     v
          +----------------------+          +------------------+
          |   Retriever Agent    | -------> |   MCP  SERVER    |
          |                      | <------- | (lists kb files) |
          +----------------------+          +------------------+
                     |    ^
                     |    |  top 4 chunks
                     |    |
                     |  +--------------------+
                     |  |    CHROMA  DB      |
                     |  +--------------------+
                     v
          +----------------------+          +------------------+
          |   Response Agent     | -------> |  OLLAMA llama3.2 |
          +----------------------+ <------- +------------------+
                     |
                     v
          +----------------------+
          |   Output Guardrail   |   hides sensitive data
          +----------------------+
                     |
                     v
          +----------------------+          +------------------+
          |   Evaluator Agent    | -------> |  RAGAS + Ollama  |
          +----------------------+ <------- +------------------+
                     |
                     v
                    END
              (answer + scores)

The PDFs in `kb/` are read once at start-up, split into chunks, turned into
embeddings and stored in Chroma before the graph runs.


To see the graph : 

python show_graph.py

It prints the workflow in the terminal and saves `graph.png`:

![LangGraph workflow](graph.png)

This does not need Ollama, so you can run it at any time - it is the
quickest way to check your setup works.



Step 1 - Install Ollama

1. Download and install from <https://ollama.com/download>
2. Open a new terminal and check it works:

ollama --version

3. Download the two models used by this project:


ollama pull llama3.2

ollama pull nomic-embed-text

4. Leave Ollama running in the background.

 Step 2 - Create the Python environment

Python 3.10 or newer is required.

python -m venv .venv

.venv\Scripts\Activate.bat 

 Step 3 - Install the dependencies

pip install -r requirements.txt

Step 4 - Configuration

The models need no API key, because everything runs locally through Ollama.

All settings live in src/config.py:

 Step 5 - Turn on LangSmith tracing

Observability uses LangSmith. Get a key from
<https://smith.langchain.com> and set these in your env before running.

LANGSMITH_TRACING = "true"


LANGSMITH_API_KEY = "your-key-here"

3. Execution Steps

Put your PDF files in the `kb/` folder, then run:

python main.py

### Sample input

The question is set at the top of `main.py`:

QUESTION = "What certification information is available?"

Change that line to ask something else.

### Expected output

The run prints four sections in this order:

1. The LangSmith tracing status and the vector store being built
2. Graph execution - each node announces itself as it runs
3. Final output - the question and the answer
4. RAGAS evaluation - the scores and their interpretation

============================================================
ENTERPRISE KNOWLEDGE ASSISTANT
============================================================
LangSmith tracing is ON (project: enterprise-knowledge-assistant)

===== BUILDING VECTOR STORE =====
34 chunks indexed

============================================================
GRAPH EXECUTION
============================================================

===== INPUT GUARDRAIL =====
Question allowed

===== RETRIEVER AGENT =====
MCP found 1 file(s): ['Claude_Certified_Architect_-_Foundations_-_Exam_Guide.pdf']
Retrieved 4 chunks

===== RESPONSE AGENT =====
Answer written

===== OUTPUT GUARDRAIL =====
Answer is clean

===== EVALUATOR AGENT =====
Running RAGAS. This takes a while on a local model...
Scoring finished

============================================================
FINAL OUTPUT
============================================================

QUESTION:
What certification information is available?

ANSWER:
The Claude Certification Program Exam guide provides ...

============================================================
RAGAS EVALUATION
============================================================

Faithfulness    : 1.00
Answer Relevancy: 0.93

Interpretation:
Faithfulness is 0.86 (good) - this is how much of the answer is
actually supported by the retrieved context.
Answer Relevancy is 0.91 (good) - this is how well the answer
addresses the question.
```

The full node-by-node trace, with every input and output, is in the
LangSmith dashboard

### Running it as a web page instead

streamlit run app.py

It opens in your browser at <http://localhost:8501>. Type a question,
press Ask, and it shows:

* the answer
* the two RAGAS scores side by side, with the interpretation
* which files MCP found, and the chunks the answer was based on

It uses exactly the same graph as `main.py` - nothing is duplicated.
The documents are indexed once and kept, so only the first question is slow
to start.

The Evaluator Agent is the slow part. RAGAS asks the local model several
extra questions, so allow a few minutes.

 5. LangGraph Design

### Graph flow


START -> input_guardrail -> retriever -> response -> output_guardrail -> evaluator -> END


The flow is linear, with no conditional edges.

To see this drawn from the code itself, run `python show_graph.py`.

### Shared state

Every node receives and updates one dictionary, defined in `src/state.py`:


question          # what was asked
contexts          # the chunks the retriever found
answer            # what the response agent wrote
retrieved_files   # file names from MCP
document_count    # file count from MCP
faithfulness      # RAGAS score
answer_relevancy  # RAGAS score
interpretation    # plain English summary of the scores

## 6. MCP Integration

Server used - A custom Filesystem MCP server, built with FastMCP (`mcp_integration/mcp_server.py`)
Transport - STDIO 
Used by - The Retriever Agent, on every run 

### Tools exposed


list_documents() -  The list of file names in `kb/`
get_document_count() - How many files are in `kb/` 
get_document_details() - Both of the above in one dictionary 

### Use case implemented

Before searching the vector database, the Retriever Agent calls
`get_document_details()` over MCP to find out which documents the knowledge
base actually contains. The file names and the count are stored in the graph
state and printed in the log, so the answer can be traced back to a real set
of source documents.

### Testing MCP on its own


python -m mcp_integration.test_mcp


Expected:


FILES:
['Claude_Certified_Architect_-_Foundations_-_Exam_Guide.pdf']

DETAILS:
{'documents': ['Claude_Certified_Architect_-_Foundations_-_Exam_Guide.pdf'], 'count': 1}


## 7. RAGAS Evaluation

### Metrics collected
Faithfulness - How much of the answer is actually supported by the retrieved context. A low score means the model invented something.
Answer Relevancy - How well the answer addresses the question that was asked.

ragas_llm = LangchainLLMWrapper(llm)
ragas_embeddings = LangchainEmbeddingsWrapper(embeddings)

### Results

Faithfulness - 1.oo
Answer Relevancy - 0.93

### Brief analysis

The assistant is told to answer only from the retrieved context, so
faithfulness is normally the higher of the two scores. Answer relevancy
depends more on whether the 4 retrieved chunks actually covered the
question - if the question is about something not in the PDF, relevancy
drops even when the answer is honest about not knowing.

## 8. Observability

Observability uses LangSmith.

