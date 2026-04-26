# nodes/evaluation.py
from langchain_core.runnables import RunnableConfig
from state import PrepState
from llm import evaluation_llm
from database import get_history, save_history
from config import WEAK_SCORE_THRESHOLD
from hybrid_evaluator import HybridEvaluator

evaluator=HybridEvaluator()

def evaluate_answers(state: PrepState, config: RunnableConfig) -> dict:
    

    
    questions = state["current_questions"]
    answers = state["current_answers"]
    role = state["role"]
    topic = state["current_topic"]

    evaluation_results=evaluator.batch_evaluate(topic,questions,answers)
    scores=[r.score for r in evaluation_results]
    avg_score = sum(scores) / len(scores)

    feedback_part=[]
    for i, result in enumerate(evaluation_results):
        feedback_part.append(
            f"Q{i+1}: Score {result.score}/10 "
            f"(method: {result.method}, confidence: {result.confidence})\n"
            f"  → {result.explanation}"
        )
    full_feedback = "\n\n".join(feedback_part)
    methods_used = [r.method for r in evaluation_results]
    embedding_ratio = methods_used.count("embedding") / len(methods_used)
    print(f"[Evaluate] Embedding usage: {embedding_ratio*100:.0f}% "
        f"({methods_used.count('embedding')}/{len(methods_used)} used embeddings only)")


    
    history = state["history"]
    current_attempts = history[role][topic].get("attempts", 0)
    history[role][topic] = {
        "score": avg_score,
        "attempts": current_attempts + 1,
        "weak": avg_score < WEAK_SCORE_THRESHOLD
    }

    
    thread_id = config["configurable"]["thread_id"]
    full_history = get_history(thread_id) or {}
    full_history[role] = history[role]
    save_history(thread_id, full_history)

    return {
        "history": history,
        "feedback": [full_feedback],
        "current_score": scores,
        "completed_this_session": state.get("completed_this_session", []) + [topic],
        "evaluation_metadata": {
            "embedding_usage_ratio": embedding_ratio,
            "avg_similarity_to_excellent": sum(r.similarity_scores.get("excellent", 0) for r in evaluation_results) / len(evaluation_results),
            "methods_used": methods_used
        }
    }