from langchain_core.runnables import RunnableConfig
from state import PrepState
from database import get_history, save_history
from config import WEAK_SCORE_THRESHOLD


def load_history(state: PrepState, config: RunnableConfig) -> dict:
    thread_id = config["configurable"]["thread_id"]
    role = state["role"]

    full_history = get_history(thread_id) or {}
    role_history = full_history.get(role, {})

    
    updated = False
    for topic in state["roadmap"]:
        if topic not in role_history:
            role_history[topic] = {"score": 0.0, "attempts": 0, "weak": False}
            updated = True

    
    if updated:
        full_history[role] = role_history
        save_history(thread_id, full_history)

    return {
        "history": {role: role_history},
        "completed_this_session": []
    }