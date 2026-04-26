from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import PrepState
from nodes.roadmap import check_roadmap
from nodes.history import load_history
from nodes.questions import generate_questions
from nodes.evaluation import evaluate_answers
from nodes.routing import choose_topic, topic_routing, routing_decision
from nodes.report import overall_feedback
from config import CHECKPOINT_DB_PATH
import sqlite3


def build_graph():
    builder = StateGraph(PrepState)

    
    builder.add_node("check_roadmap", check_roadmap)
    builder.add_node("load_history", load_history)
    builder.add_node("choose_topic", choose_topic)
    builder.add_node("generate_questions", generate_questions)
    builder.add_node("evaluate_answers", evaluate_answers)
    builder.add_node("overall_feedback", overall_feedback)

    
    builder.add_edge(START, "check_roadmap")
    builder.add_edge("check_roadmap", "load_history")
    builder.add_edge("load_history", "choose_topic")

    builder.add_conditional_edges("choose_topic", topic_routing, {
        "generate_questions": "generate_questions",
        "overall_feedback": "overall_feedback"
    })

    builder.add_edge("generate_questions", "evaluate_answers")

    builder.add_conditional_edges("evaluate_answers", routing_decision, {
        "choose_topic": "choose_topic",
        "overall_feedback": "overall_feedback"
    })

    builder.add_edge("overall_feedback", END)

    conn = sqlite3.connect(str(CHECKPOINT_DB_PATH), check_same_thread=False)
    memory = SqliteSaver(conn)
    

    return builder.compile(
        checkpointer=memory,
        interrupt_after=["generate_questions"]
    )