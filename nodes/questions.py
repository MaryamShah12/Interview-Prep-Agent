from state import PrepState
from llm import questions_llm
from config import QUESTION_TYPES

def generate_questions(state: PrepState) -> dict:
    topic = state["current_topic"]

    if ":" in topic:
        main_topic, sub_topic_str = topic.split(":", 1)
        sub_topics = [s.strip() for s in sub_topic_str.split(",")]
    else:
        main_topic = topic
        sub_topics = [topic]

    question_types_formatted = "\n".join(
        f"{i+1}. {qt.replace('_', ' ').upper()} — {_type_description(qt)}"
        for i, qt in enumerate(QUESTION_TYPES)
    )

    prompt = f"""You are a senior technical interviewer preparing interview questions.

Topic: {main_topic}
Subtopics to cover: {', '.join(sub_topics)}

Generate exactly {len(QUESTION_TYPES)} interview questions.
Each question must strictly match its assigned type below.
Distribute subtopics naturally across the questions — don't cluster all questions on one subtopic.

Question types (one question per type, in this order):
{question_types_formatted}

Rules:
- No code writing, no debugging, no "write a function" questions
- Questions must be answerable verbally and theoretically
- Each question must clearly match its assigned type
- Vary which subtopic each question targets
- Mid-to-senior interview depth

Return only the list of questions, no labels or numbering."""

    result = questions_llm.invoke(prompt)
    return {"current_questions": result.questions}


def _type_description(qt: str) -> str:
    descriptions = {
        "definition":     "Ask what X is or how to explain X clearly",
        "why_purpose":    "Ask why X exists, what problem it solves",
        "comparison":     "Ask how X differs from Y, when to choose one over other",
        "use_case":       "Ask when and where X is applied in real world",
        "edge_case":      "Ask what breaks, fails, or goes wrong with X",
        "best_practice":  "Ask how X should be used properly, common mistakes",
        "deep_dive":      "Ask how X works internally, under the hood",
        "tradeoffs":      "Ask what you give up or gain when choosing X",
    }
    return descriptions.get(qt, qt)