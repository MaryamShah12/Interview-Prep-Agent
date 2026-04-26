import numpy as np 
from reference_bank import ReferenceBank, embedding_model, bytes_to_embedding
from models import HybridEvaluationResult
from sklearn.metrics.pairwise import cosine_similarity
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import time

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

class HybridEvaluator:

    def __init__(self):
        self.reference_bank=ReferenceBank()
    
    def evaluate(self, topic: str , question : str , user_answer: str ) -> HybridEvaluationResult:

        subtopic=self._detect_subtopic(topic, question)
        refs=self.reference_bank.get_or_create(topic, subtopic)
        user_embedding=embedding_model.encode("Represent this sentence for searching relevant passages: " + user_answer)

        similarities={}
        for tier in ["good", "great", "excellent"]:
            ref_embedding=bytes_to_embedding(refs[f"{tier}_embedding"])
            sim=cosine_similarity([ref_embedding], [user_embedding])[0][0]
            similarities[tier]=float(sim)

        
        if similarities["excellent"] >= 0.72 :
            score=8.0+ (similarities["excellent"]-0.72)*8
            return HybridEvaluationResult(
                score=round(score, 1),
                method="embedding",
                confidence="high",
                similarity_scores=similarities,
                explanation=f"Strong match to excellent reference for '{subtopic}' ({similarities['excellent']:.2f} similarity)"
            )
        elif similarities["good"] >= 0.58 and similarities["great"] < 0.52:
            
            score = 5.0 + (similarities["good"] - 0.58) * 10
            return HybridEvaluationResult(
                score=round(score, 1),
                method="embedding",
                confidence="high",
                similarity_scores=similarities,
                explanation=f"Matches good reference for '{subtopic}' ({similarities['good']:.2f}) but lacks depth of great/excellent"
            )
        elif all(s < 0.35 for s in similarities.values()):
            
            best = max(similarities.values())
            score = best * 10
            return HybridEvaluationResult(
                score=round(score, 1),
                method="embedding",
                confidence="high",
                similarity_scores=similarities,
                explanation=f"Poor match to all '{subtopic}' references (best: {best:.2f}), likely off-topic or incorrect"
            )
        else :
            llm_result=self._llm_evaluate(question,user_answer,similarities, subtopic)
            return llm_result
        

    def _detect_subtopic(self, topic : str, question : str) -> str :

        if ":" not in topic:
            return topic
        
        _, sub_topics_str=topic.split(":", 1)
        sub_topics=[s.strip() for s in sub_topics_str.split(",")]

        if len(sub_topics) == 1 :
            return sub_topics[0]
        
        question_embedding=embedding_model.encode( "Represent this sentence for searching relevant passages: " + question)

        best_subtopic=None
        best_sim=-1

        for sub in sub_topics:
            sub_emb=embedding_model.encode( "Represent this sentence for searching relevant passages: " + sub)
            sim=cosine_similarity([sub_emb], [question_embedding])[0][0]
            if sim > best_sim:
                best_subtopic=sub
                best_sim=sim
        return best_subtopic
    
    def _llm_evaluate(self, question: str, user_answer: str, similarities: dict, subtopic: str) -> HybridEvaluationResult:
        
        prompt = f"""You are a strict technical interviewer evaluating a candidate's answer.

Topic/Subtopic: {subtopic}
Question: {question}
Candidate's Answer: {user_answer}

Context for your evaluation:
- Similarity to reference answers: {similarities}
- The embedding model found this answer ambiguous (not clearly good or bad)

Your task:
1. Evaluate the answer for correctness, depth, and clarity
2. Assign a score from 0-10
3. Explain your reasoning briefly

Respond in this exact format:
Score:[number]
Explanation: [your reasoning]"""
        
        response = llm.invoke(prompt).content

        try:
            score_line = [line for line in response.split('\n') if 'Score:' in line][0]
            score = float(score_line.split(':')[1].strip())
        except Exception:
            
            score = 5.0

        
        score = max(0, min(10, score))

        return HybridEvaluationResult(
            score=round(score, 1),
            method="hybrid",
            confidence="medium",
            similarity_scores=similarities,
            explanation=f"LLM evaluated due to ambiguous similarities for '{subtopic}'. LLM reasoned: {response[:100]}..."
        )
         
        
    def batch_evaluate(self, topic: str, questions: list, answers: list) -> list:
        results = []
        for q, a in zip(questions, answers):
            result = self.evaluate(topic, q, a)
            results.append(result)
            time.sleep(3)
        return results

           


    




