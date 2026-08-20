from langgraph.graph import (
    StateGraph,
    END
)

from src.state import AgentState

from src.guardrails.input_guardrail import (
    input_guardrail_agent
)

from src.guardrails.output_guardrail import (
    output_guardrail_agent
)

from src.retriever import (
    retriever_agent
)

from src.response_agent import (
    response_agent
)

from src.evaluator import (
    evaluator_agent
)


def build_graph():

    workflow = StateGraph(
        AgentState
    )

    # ----- the nodes -----
    workflow.add_node(
        "input_guardrail",
        input_guardrail_agent
    )

    workflow.add_node(
        "retriever",
        retriever_agent
    )

    workflow.add_node(
        "response",
        response_agent
    )

    workflow.add_node(
        "output_guardrail",
        output_guardrail_agent
    )

    workflow.add_node(
        "evaluator",
        evaluator_agent
    )

    # ----- the order they run in -----
    workflow.set_entry_point(
        "input_guardrail"
    )

    workflow.add_edge(
        "input_guardrail",
        "retriever"
    )

    workflow.add_edge(
        "retriever",
        "response"
    )

    workflow.add_edge(
        "response",
        "output_guardrail"
    )

    workflow.add_edge(
        "output_guardrail",
        "evaluator"
    )

    workflow.add_edge(
        "evaluator",
        END
    )

    return workflow.compile()
