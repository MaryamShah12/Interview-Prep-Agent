from pydantic import BaseModel, Field


class StructuredRoadmap(BaseModel):
    topics: list[str] = Field(
        description=(
            "Generate a list of interview topics for the given role. "
            "Each item should be a subject area with key subtopics. "
            "Example: 'Python: loops, file handling, TypedDict' "
            "or 'Linear Algebra: matrix ops, eigenvalues, dot product'"
        )
    )


class QuestionsList(BaseModel):
    questions: list[str] = Field(
        description=(
            "Generate exactly 10 high-quality interview questions for the given topic. "
            "Each question should be clear, concise, and conceptually challenging. "
            "Questions must cover the provided subtopics with a balanced distribution, "
            "focusing on important and commonly asked concepts. "
            "Avoid trivial, vague, or overly basic questions. "
            "Do not include answers or explanations. "
            "Each item should be a single well-formed interview question."
        )
    )


class AnswerEvaluation(BaseModel):
    scores: list[float] = Field(
        description="Score for each answer from 0-10, one per question"
    )
    feedback: str = Field(
        description="Brief explanation of what was correct and what was missing"
    )

class HybridEvaluationResult(BaseModel):
    score: float = Field(description="Final score from 0-10")
    method: str = Field(description="Which method was used: 'embedding', 'llm', or 'hybrid'")
    confidence: str = Field(description="How confident we are: 'high', 'medium', or 'low'")
    similarity_scores: dict = Field(description="Similarity to each reference tier")
    explanation: str = Field(description="Why this score was given")