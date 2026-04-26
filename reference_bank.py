import sqlite3 
import json 
from langchain_google_genai import ChatGoogleGenerativeAI
from datetime import datetime
from sentence_transformers import SentenceTransformer
import numpy as np
from dotenv import load_dotenv
import time

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")
embedding_model = SentenceTransformer('BAAI/bge-base-en-v1.5')

class ReferenceBank:

    def __init__(self, db_path : str = "interview_prep.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_table()
    
    def _create_table(self):
        """
        Create table if not exists.
        Now we have a composite primary key: (topic, subtopic)
        This allows storing separate references for each subtopic within a topic.
        """
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS reference_bank (
                topic TEXT NOT NULL,
                subtopic TEXT NOT NULL,
                good_answer TEXT NOT NULL,
                great_answer TEXT NOT NULL,
                excellent_answer TEXT NOT NULL,
                good_embedding BLOB NOT NULL,
                great_embedding BLOB NOT NULL,
                excellent_embedding BLOB NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (topic, subtopic)
            )
        """)
        self.conn.commit()

    def get_or_create(self,topic : str , subtopic : str) -> dict : 
            cached=self._load_from_db(topic, subtopic)
            if cached:
                return cached
            if ":" in topic:
                main_topic, _ = topic.split(":", 1)
                 
                main_topic = main_topic.strip()
            
            else:
                main_topic = topic
           
            
            references=self._generate_subtopic_references(main_topic, subtopic)
            self._save_to_db(topic, subtopic, references)
            return references
       
        
    def _generate_subtopic_references(self, main_topic: str , subtopic : str) -> dict :


        concept_prompt = f"""You are a senior expert in {main_topic}.

Subtopic: {subtopic}

Your output will be used to generate evaluation references for these specific question types:
- Definition: what it is, core mechanics
- Why/Purpose: problem it solves, motivation behind it
- Comparison: how it differs from alternatives (be specific with names)
- Use Case: real world scenarios where it applies
- Edge Case: what breaks, failure modes, known limitations
- Best Practice: how to use it correctly, common mistakes to avoid
- Deep Dive: internals, how it actually works under the hood
- Tradeoffs: what you gain vs what you sacrifice

IMPORTANT — Types and Categories:
If '{subtopic}' has multiple types, variants, or categories, expand EACH one explicitly.
Do not just list them — for each type cover:
- What distinguishes it from other types
- When specifically to use it
- Its own edge cases and failure modes
- Concrete real-world examples

Examples of what this means:
- Supervised Learning → cover Classification vs Regression vs Ranking separately, 
  each with their own algorithms, loss functions, and failure modes
- Loops → cover for vs while vs nested vs list comprehension separately,
  each with complexity, when to prefer, and common bugs
- Neural Networks → cover Feedforward vs CNN vs RNN vs Transformer separately,
  each with architecture details, suitable tasks, and known limitations
- Regularization → cover L1 vs L2 vs Dropout vs Early Stopping separately,
  each with mathematical intuition and when one beats another

Apply this same depth to '{subtopic}' — identify all its types/variants first,
then expand each one thoroughly before covering the general angles above.

Be extremely specific and technical. Include exact names, numbers, mechanisms.
This is used to score candidate answers so missing concepts means unfair scoring."""
        for attempt in range(3):
            try:
                concept_map = llm.invoke(concept_prompt).content.strip()
                time.sleep(10)
                break
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    wait = (attempt + 1) * 30
                    print(f"[ReferenceBank] Rate limited, waiting {wait}s...")
                    time.sleep(wait)
                else:
                    raise
            
                   
            
        prompts = {
            "good": f"""Topic: {main_topic} — Subtopic: {subtopic}

Concept map:
{concept_map}

Write a basic-level reference answer (5-6/10) about {subtopic}:
- Surface definitions, partially correct
- Misses internals and tradeoffs
- 150-200 words""",

            "great": f"""Topic: {main_topic} — Subtopic: {subtopic}

Concept map:
{concept_map}

Write a solid reference answer (7-8/10) about {subtopic}:
- Accurate explanations with comparisons
- Covers variants and tradeoffs
- Mentions performance characteristics
- Practical use cases
- 250-350 words""",

            "excellent": f"""Topic: {main_topic} — Subtopic: {subtopic}

Concept map:
{concept_map}

Write an expert reference answer (9-10/10) about {subtopic}:
- Deep internals: exactly how it works under the hood
- All variants compared with precise reasons (e.g. ReLU vs Leaky ReLU 
  vs ELU — dead neuron problem, gradient flow, negative saturation)
- Failure modes and edge cases with explanations
- Production implications and real mistakes engineers make
- Connects to related subtopics in {main_topic}
- 400-500 words""",
        }
        refs={}
        for tier, prompt in prompts.items():
            for attempt in range(3):  # same retry wraps each tier call
                try:
                    refs[f"{tier}_answer"] = llm.invoke(prompt).content.strip()
                    time.sleep(10)
                    break
                except Exception as e:
                    if "429" in str(e) and attempt < 2:
                        wait = (attempt + 1) * 30
                        print(f"[ReferenceBank] Rate limited on {tier}, waiting {wait}s...")
                        time.sleep(wait)
                    else:
                        raise
            embedding = embedding_model.encode(refs[f"{tier}_answer"])
            refs[f"{tier}_embedding"] = embedding.tobytes()
        
        return refs

            
        
    def _load_from_db(self, topic: str, subtopic: str) -> dict:
        
        self.cursor.execute(
            "SELECT * FROM reference_bank WHERE topic = ? AND subtopic = ?", 
            (topic, subtopic)
        )
        row = self.cursor.fetchone()
        if not row:
            return None

        return {
            "topic": row[0],
            "subtopic": row[1],
            "good_answer": row[2],
            "great_answer": row[3],
            "excellent_answer": row[4],
            "good_embedding": row[5],
            "great_embedding": row[6],
            "excellent_embedding": row[7],
            "created_at": row[8]
        }
            
      
    
    def _save_to_db(self, topic: str, subtopic: str, references: dict):
        """
        Save references for a specific topic + subtopic combination.
        """
        self.cursor.execute("""
            INSERT OR REPLACE INTO reference_bank 
            (topic, subtopic, good_answer, great_answer, excellent_answer,
             good_embedding, great_embedding, excellent_embedding, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            topic,
            subtopic,
            references["good_answer"],
            references["great_answer"],
            references["excellent_answer"],
            references["good_embedding"],
            references["great_embedding"],
            references["excellent_embedding"],
            datetime.now().isoformat()
        ))
        self.conn.commit()

def bytes_to_embedding(embedding_bytes: bytes) -> np.ndarray:
    return np.frombuffer(embedding_bytes, dtype=np.float32)
    
    



        