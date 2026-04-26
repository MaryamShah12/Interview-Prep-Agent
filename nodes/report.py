# nodes/report.py
from state import PrepState
from llm import report_llm


def overall_feedback(state: PrepState) -> dict:
    history = state["history"]
    role = state["role"]
    role_history = history.get(role, {})

    prompt = f"""You are a strict, data-driven technical evaluator.

Your task is to analyze a candidate's overall performance for a given role based ONLY on the provided data.

Input You Will Receive:
1. Role (e.g., AI Engineer, Backend Developer, etc.)
2. Performance data per topic:
   - score (0–10)
   - attempts (number of times practiced/tested)
   - weak (boolean flag, precomputed — DO NOT override or recalculate)
3. A list of previous feedback strings corresponding to each topic.

Instructions:
- Your evaluation MUST be strictly based on the given data.
- Do NOT hallucinate, assume, or add any external knowledge.
- Do NOT invent strengths or weaknesses that are not supported by the data.
- Respect the provided "weak" flag but also use the score to judge depth of understanding.
- A score around 5 indicates partial understanding — treat it as an area needing improvement even if not marked weak.

Analysis Guidelines:
- Identify overall strengths (topics with consistently high scores and low attempts).
- Identify weaknesses (low scores, high attempts, or marked weak).
- Detect patterns:
  - High attempts + low score → struggling topic
  - Low attempts + low score → under-practiced topic
  - High score + low attempts → strong grasp
- Use the provided per-topic feedback to enrich your understanding, but do NOT repeat it verbatim — synthesize it.

Output Requirements:
- Provide ONE overall evaluation for the entire role (NOT per topic).
- The feedback must include:
  1. Overall performance summary
  2. Key strengths
  3. Key weaknesses
  4. Learning gaps or missing areas
  5. Clear, actionable improvement suggestions

Strict Constraints:
- Do NOT generate per-topic feedback.
- Do NOT mention raw data formatting (like JSON structure).
- Do NOT contradict the given data.
- Keep the tone honest, critical, and professional — not overly harsh, not overly polite.
- Avoid generic advice — base everything on the provided data.

Role: {role}

Performance Data:
{role_history}

Topic-wise Feedback History:
{state['feedback']}"""

    result = report_llm.invoke(prompt)
    return {"final_report": result.content}