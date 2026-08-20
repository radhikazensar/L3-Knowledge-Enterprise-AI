
import math

from datasets import Dataset

from ragas import evaluate

from ragas.metrics import (
    faithfulness,
    answer_relevancy
)

from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

from src.config import (
    llm,
    embeddings
)

# Wrap the same ChatOllama and OllamaEmbeddings the rest of the app uses,
# so RAGAS scores with local models instead of OpenAI.
ragas_llm = LangchainLLMWrapper(llm)
ragas_embeddings = LangchainEmbeddingsWrapper(embeddings)


def _describe(score):
    """Turn a score between 0 and 1 into a word."""

    if score >= 0.8:
        return "good"

    if score >= 0.5:
        return "acceptable"

    return "weak"


def evaluator_agent(state):

    print("\n===== EVALUATOR AGENT =====")
    print("Running RAGAS. This takes a while on a local model...")

    dataset = Dataset.from_dict(
        {
            "question": [state["question"]],
            "answer": [state["answer"]],
            "contexts": [state["contexts"]]
        }
    )

    results = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy
        ],
        llm=ragas_llm,
        embeddings=ragas_embeddings
    )

    scores = results.to_pandas()

    faith = float(scores["faithfulness"][0])
    relevancy = float(scores["answer_relevancy"][0])

    # A small local model sometimes fails to score and returns "nan".
    # Report that honestly instead of printing a confusing "nan".
    if math.isnan(faith) or math.isnan(relevancy):

        interpretation = (
            "RAGAS could not calculate a score this time. "
            "This happens when the local model does not reply in the "
            "format RAGAS expects. Try running it again."
        )

    else:

        interpretation = (
            f"Faithfulness is {faith:.2f} ({_describe(faith)}) - "
            "this is how much of the answer is actually supported by "
            "the retrieved context.\n"
            f"Answer Relevancy is {relevancy:.2f} "
            f"({_describe(relevancy)}) - "
            "this is how well the answer addresses the question."
        )

    print("Scoring finished")

    return {
        "faithfulness": faith,
        "answer_relevancy": relevancy,
        "interpretation": interpretation
    }
