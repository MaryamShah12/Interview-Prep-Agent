# 🎯 Interview Prep Agent

A stateful AI agent that prepares you for technical interviews. Pick a role, get a structured roadmap, answer real interview questions, and receive scored feedback. It tracks what you're weak at and keeps coming back to those topics until you improve.

Built this to learn LangGraph. Ended up going way deeper than expected.

---

## What It Does

You select a role like Backend Developer or AI Engineer, give yourself a session ID, and the agent handles the rest. It generates a role-specific roadmap, picks the most relevant topic to start with, asks you 8 typed questions, scores your answers, and at the end produces a full performance report. Next session it picks up exactly where you left off and prioritizes whatever you struggled with.

The frontend is a clean dark Streamlit UI question cards, per-question score bars, expandable feedback, and a downloadable final report.

---

## How It Works

Everything runs on a LangGraph graph with SQLite checkpointing and a human in the-loop interrupt after questions are generated so you can actually type your answers before evaluation runs.

```
Role Selection
     │
     ▼
Roadmap Generation (cached per role in SQLite)
     │
     ▼
History Loading (scores and attempts from previous sessions)
     │
     ▼
Topic Selection (weak topics first, then unvisited)
     │
     ▼
Reference Generation (subtopic-level, cached forever)
     │
     ▼
Question Generation (8 typed questions per topic)
     │
  [INTERRUPT — you answer here]
     │
     ▼
Hybrid Evaluation (embeddings + LLM fallback)
     │
     ▼
Score update → loop or final report
```

---

## The Evaluation System

This is where most of the iteration happened.

The obvious approach is just asking an LLM to score every answer. It works, but it's slow and expensive across 8 questions per topic. I wanted to explore whether semantic similarity could carry some of that load and only fall back to LLM when genuinely needed.

**First attempt** was generating three reference answers per topic (good/great/excellent) and scoring user answers via cosine similarity. Didn't work well. Topic-level references are too broad a reference for "Machine Learning" covers everything from gradient descent to SVMs. A specific answer about ReLU dead neurons barely overlaps semantically even when it's correct.

**What I switched to** was subtopic-level references using chain prompting. First call builds a concept map that expands the subtopic into every variant, comparison, edge case, and failure mode a strong candidate should know. Three more calls generate tiered reference answers grounded in that concept map. Much richer, much more targeted. All of it cached permanently so it's a one-time cost.

I also switched embedding models from `all-MiniLM-L6-v2` to `BAAI/bge-base-en-v1.5`. MiniLM is general purpose and trained mostly on web text. BGE is trained on technical and academic content which matters a lot here. BGE also uses a query/passage prefix pattern that improves retrieval accuracy.

The scoring logic: compute cosine similarity between the user's answer and the three reference tiers. High similarity to the excellent reference scores via embedding directly. Everything clearly below threshold is flagged as off-topic. Everything in between most real answers goes to LLM fallback which reads the answer properly and scores it.

Embeddings reliably catch clearly excellent answers and clearly wrong ones. The harder case is shallow but correct vs genuinely deep both contain the same vocabulary so BGE sees similar overlap regardless of actual understanding. For vocabulary heavy domains like Deep Learning this gets worse. LLM fallback handles these cases correctly where embeddings fall short.

---

## Question Types

Each topic generates exactly 8 questions, one per fixed type. This constrains the answer space and makes the reference bank actually useful since references are built to cover these exact angles.

| Type | What It Tests |
|------|--------------|
| Definition | What X is, core mechanics |
| Why/Purpose | Problem X solves |
| Comparison | X vs Y, when to choose |
| Use Case | Real world application |
| Edge Case | Failure modes, limitations |
| Best Practice | How to use X correctly |
| Deep Dive | Internals, under the hood |
| Tradeoffs | What you gain vs sacrifice |

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | LangGraph |
| LLM | Google Gemini 2.5 Flash / 2.0 Flash Lite |
| Embeddings | BAAI/bge-base-en-v1.5 |
| Storage | SQLite |
| Frontend | Streamlit |

---

## Supported Roles

Data Scientist, Backend Developer, Frontend Developer, DevOps Engineer, Cybersecurity Analyst, Data Analyst, AI Engineer, Flutter/Mobile Developer

---

## Getting Started

```bash
git clone https://github.com/MaryamShah12/Interview-Prep-Agent.git
cd Interview-Prep-Agent
pip install -r requirements.txt
```

Create a `.env` file:
```
GOOGLE_API_KEY=your_key_here
```

Run:
```bash
streamlit run streamlit_app.py
```

First run for a role takes a few minutes the system generates semantic references for every subtopic in that role's roadmap. This involves several LLM calls and free tier Gemini has rate limits, so there's intentional spacing between calls. Everything is cached after that and subsequent sessions are instant.

---

## Project Structure

```
Interview-Prep-Agent/
├── streamlit_app.py         # Frontend — all UI logic lives here
├── graph.py                 # LangGraph graph definition
├── state.py                 # TypedDict state schema
├── config.py                # Roles, models, question types
├── database.py              # SQLite helpers
├── hybrid_evaluator.py      # Hybrid scoring system
├── reference_bank.py        # Reference generation and caching
├── models.py                # Pydantic models
└── nodes/
    ├── roadmap.py           # Roadmap generation
    ├── history.py           # Session history
    ├── questions.py         # Question generation
    ├── evaluation.py        # Answer evaluation
    ├── routing.py           # Topic selection logic
    └── report.py            # Final report
```

---

## Known Limitations

Embeddings over-score on vocabulary-heavy topics where shallow answers still contain the right keywords. First run per role is slow due to free tier rate limits. Reference quality depends on what Gemini generates, which is occasionally too generic for niche subtopics.

---

## What I Actually Learned

Started this to learn LangGraph. Ended up understanding why embedding-based evaluation breaks on technical content, how to design caching layers that make expensive one-time operations invisible on repeat runs, and that something as deceptively simple as "score an answer 0-10" has a lot of depth once you actually care about getting it right.

---

