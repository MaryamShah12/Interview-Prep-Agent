
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "interview_prep.db"
CHECKPOINT_DB_PATH = BASE_DIR / "checkpoints.db"


ROADMAP_MODEL = "gemini-2.5-flash-lite"
EVAL_MODEL = "models/gemini-2.5-flash"


ROLES = [
    "Data Scientist",
    "Backend Developer",
    "Frontend Developer",
    "DevOps Engineer",
    "Cybersecurity Analyst",
    "Data Analyst",
    "AI Engineer", 
    "Flutter-Mobile App devloper",
    
]

QUESTION_TYPES = [
    "definition",      # What is X, explain X
    "why_purpose",     # Why do we use X, what problem does it solve
    "comparison",      # X vs Y, when to choose one over the other
    "use_case",        # When and where would you apply X in real world
    "edge_case",       # What can go wrong, limitations, failure modes
    "best_practice",   # How should X be used properly, common mistakes
    "deep_dive",       
    "tradeoffs",       
]
WEAK_SCORE_THRESHOLD = 5.0
QUESTIONS_PER_TOPIC = 10