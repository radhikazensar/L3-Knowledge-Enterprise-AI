
from typing import List
from typing_extensions import TypedDict


class AgentState(TypedDict):

    question: str

    contexts: List[str]

    answer: str

    retrieved_files: List[str]

    document_count: int

    faithfulness: float
    answer_relevancy: float

    interpretation: str
