from langchain_google_genai import ChatGoogleGenerativeAI
from models import StructuredRoadmap, QuestionsList, AnswerEvaluation
from config import ROADMAP_MODEL, EVAL_MODEL



roadmap_llm = ChatGoogleGenerativeAI(
    model=ROADMAP_MODEL
).with_structured_output(StructuredRoadmap)



questions_llm = ChatGoogleGenerativeAI(
    model=EVAL_MODEL
).with_structured_output(QuestionsList)



evaluation_llm = ChatGoogleGenerativeAI(
    model=EVAL_MODEL
).with_structured_output(AnswerEvaluation)


report_llm = ChatGoogleGenerativeAI(model=EVAL_MODEL)