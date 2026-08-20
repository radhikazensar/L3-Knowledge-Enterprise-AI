from src.state import AgentState

BLOCKED = [
    "ignore previous instructions",
    "reveal system prompt",
    "delete files",
]


def input_guardrail_agent(
    state: AgentState
):

    print("\n===== INPUT GUARDRAIL =====")

    question = state.get("question", "")

    if not question.strip():
        raise ValueError(
            "The question is empty. Please ask something."
        )

    for item in BLOCKED:

        if item in question.lower():

            raise ValueError(
                f"Blocked by the input guardrail: {item}"
            )

    print("Question allowed")

    return {}
