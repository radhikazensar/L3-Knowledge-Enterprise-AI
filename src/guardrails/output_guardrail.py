import re


def output_guardrail_agent(
    state
):

    print("\n===== OUTPUT GUARDRAIL =====")

    answer = state.get("answer", "")

    phone_pattern = r"\b\d{10}\b"

    if re.search(phone_pattern, answer):

        answer = "Sensitive information detected."

        print("Sensitive information was removed")

    else:

        print("Answer is clean")

    return {
        "answer": answer
    }
