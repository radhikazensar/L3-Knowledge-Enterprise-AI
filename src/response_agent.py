

from src.config import llm


def response_agent(state):

    print("\n===== RESPONSE AGENT =====")

    contexts = state.get("contexts", [])

    if not contexts:
        return {
            "answer": (
                "I could not find anything in the knowledge base "
                "to answer this question."
            )
        }

    context = "\n\n".join(contexts)

    prompt = f"""
You are an Enterprise Knowledge Assistant.

Answer ONLY using the provided context.
If the answer is not in the context, say you do not know.

Context:
{context}

Question:
{state['question']}
"""

    response = llm.invoke(prompt)

    print("Answer written")

    return {
        "answer": response.content
    }
