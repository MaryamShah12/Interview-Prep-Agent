# nodes/routing.py
from state import PrepState
from reference_bank import ReferenceBank
import time

reference=ReferenceBank()


def choose_topic(state: PrepState) -> dict:
    history = state["history"]
    role = state["role"]
    role_history = history.get(role, {})
    done_this_session = state.get("completed_this_session", [])

    chosen_topic = None

    # priority 1 — weak topics
    for topic, data in role_history.items():
        if data["weak"] and topic not in done_this_session:
            chosen_topic = topic
            break

    # priority 2 — never attempted
    if chosen_topic is None:
        for topic, data in role_history.items():
            if data["attempts"] == 0 and topic not in done_this_session:
                chosen_topic = topic
                break

    # nothing left
    if chosen_topic is None:
        return {"current_topic": ""}

    # generate references for chosen topic ONLY, with safe delays
    if ":" in chosen_topic:
        _, sub_topic_str = chosen_topic.split(":", 1)
        sub_topics = [s.strip() for s in sub_topic_str.split(",")]
    else:
        sub_topics = [chosen_topic]

    print(f"\n[Prep] Preparing references for: {chosen_topic}")
    print(f"[Prep] This may take a few minutes on first run...")
    
    for sub in sub_topics:
        if not reference._load_from_db(chosen_topic, sub):
            print(f"[Prep] Generating: {sub}")
            reference.get_or_create(chosen_topic, sub)
            time.sleep(20)  # 20s between subtopics
        else:
            print(f"[Prep] Already cached: {sub}")

    return {"current_topic": chosen_topic}


def topic_routing(state: PrepState) -> str:
    """Called by add_conditional_edges after choose_topic."""
    if state["current_topic"] == "":
        return "overall_feedback"
    return "generate_questions"


def routing_decision(state: PrepState) -> str:
    """Called by add_conditional_edges after evaluate_answers."""
    history = state["history"]
    role_history = history.get(state["role"], {})
    done_this_session = state.get("completed_this_session", [])

    for topic, data in role_history.items():
        if topic not in done_this_session:
            if data["weak"] or data["attempts"] == 0:
                return "choose_topic"

    return "overall_feedback"