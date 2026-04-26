# state.py
from typing import TypedDict, Annotated
from operator import add


class PrepState(TypedDict):
    role: str
    roadmap: list[str]
    current_topic: str
    current_questions: list[str]
    current_answers: list[str]
    current_score: list[float]
    history: dict
    final_report: str
    feedback: Annotated[list[str], add]
    completed_this_session: list[str]