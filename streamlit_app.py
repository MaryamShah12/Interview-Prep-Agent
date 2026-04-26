import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from graph import build_graph
from database import init_db
from config import ROLES


st.set_page_config(
    page_title="Interview Prep Agent",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@300;400;500&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
}

.stApp {
    background: #0b0c0f;
    color: #e8e4dc;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, header, footer { visibility: hidden; }

/* ── Hero title ── */
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: clamp(2.2rem, 6vw, 3.8rem);
    color: #f0ebe0;
    line-height: 1.1;
    margin: 0 0 6px 0;
    letter-spacing: -0.02em;
}

.hero-sub {
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: #6b6760;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 48px;
}

/* ── Cards / containers ── */
.card {
    background: #131417;
    border: 1px solid #242528;
    border-radius: 12px;
    padding: 28px 32px;
    margin-bottom: 20px;
}

.topic-badge {
    display: inline-block;
    background: #1e3a2f;
    color: #4ade80;
    border: 1px solid #2d5c42;
    border-radius: 6px;
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 4px 12px;
    margin-bottom: 20px;
}

/* ── Question card ── */
.q-card {
    background: #0f1012;
    border-left: 3px solid #c9a84c;
    border-radius: 0 8px 8px 0;
    padding: 18px 22px;
    margin-bottom: 14px;
    font-size: 0.95rem;
    color: #d6d0c5;
    line-height: 1.65;
}

.q-number {
    font-size: 0.66rem;
    letter-spacing: 0.2em;
    color: #c9a84c;
    text-transform: uppercase;
    margin-bottom: 6px;
}

/* ── Score bar ── */
.score-wrap {
    margin: 10px 0 6px 0;
}

.score-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.75rem;
    color: #7a756c;
    margin-bottom: 4px;
}

.score-bar-bg {
    background: #1c1d20;
    border-radius: 4px;
    height: 8px;
    overflow: hidden;
}

.score-bar-fill {
    height: 8px;
    border-radius: 4px;
    transition: width 0.6s ease;
}

/* ── Feedback box ── */
.feedback-box {
    background: #111215;
    border: 1px solid #1e3a2f;
    border-radius: 8px;
    padding: 18px 22px;
    font-size: 0.82rem;
    color: #9fa89e;
    line-height: 1.7;
    white-space: pre-wrap;
    font-family: 'DM Mono', monospace;
    max-height: 320px;
    overflow-y: auto;
}

/* ── Final report ── */
.report-container {
    background: #0f1012;
    border: 1px solid #2a2b2f;
    border-radius: 14px;
    padding: 36px 40px;
}

.report-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.8rem;
    color: #f0ebe0;
    margin-bottom: 6px;
}

.report-role {
    font-size: 0.72rem;
    letter-spacing: 0.18em;
    color: #c9a84c;
    text-transform: uppercase;
    margin-bottom: 28px;
}

.report-body {
    font-size: 0.88rem;
    color: #c8c2b8;
    line-height: 1.8;
    white-space: pre-wrap;
}

/* ── Progress indicator ── */
.progress-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 28px;
}

.prog-pill {
    font-size: 0.65rem;
    padding: 4px 10px;
    border-radius: 100px;
    letter-spacing: 0.08em;
    border: 1px solid;
}

.prog-done {
    background: #1a2e23;
    color: #4ade80;
    border-color: #2d4a38;
}

.prog-active {
    background: #2a2410;
    color: #c9a84c;
    border-color: #4a3e20;
}

.prog-pending {
    background: #18191c;
    color: #4a4845;
    border-color: #28292c;
}

/* ── Streamlit widget overrides ── */
.stSelectbox > div > div {
    background: #131417 !important;
    border: 1px solid #2a2b2f !important;
    border-radius: 8px !important;
    color: #e8e4dc !important;
}

.stTextInput > div > div > input {
    background: #131417 !important;
    border: 1px solid #2a2b2f !important;
    border-radius: 8px !important;
    color: #e8e4dc !important;
    font-family: 'DM Mono', monospace !important;
}

.stTextArea > div > div > textarea {
    background: #0f1012 !important;
    border: 1px solid #2a2b2f !important;
    border-radius: 8px !important;
    color: #d6d0c5 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.88rem !important;
    line-height: 1.65 !important;
}

.stTextArea > div > div > textarea:focus {
    border-color: #c9a84c !important;
    box-shadow: 0 0 0 1px #c9a84c22 !important;
}

/* Primary button */
.stButton > button[kind="primary"] {
    background: #c9a84c !important;
    color: #0b0c0f !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.1em !important;
    padding: 10px 28px !important;
    font-weight: 500 !important;
}

.stButton > button[kind="primary"]:hover {
    background: #dbb95a !important;
}

/* Secondary button */
.stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #7a756c !important;
    border: 1px solid #2a2b2f !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.08em !important;
}

.stButton > button[kind="secondary"]:hover {
    border-color: #4a4845 !important;
    color: #e8e4dc !important;
}

/* Divider */
hr { border-color: #1e1f22 !important; }

/* Labels */
.stSelectbox label, .stTextInput label, .stTextArea label {
    color: #6b6760 !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    font-family: 'DM Mono', monospace !important;
}

/* Spinner */
.stSpinner > div { border-top-color: #c9a84c !important; }
</style>
""", unsafe_allow_html=True)


# ─── State helpers ──────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "screen": "setup",          
        "graph": None,
        "config": None,
        "role": None,
        "thread_id": None,
        "topic": "",
        "questions": [],
        "answers": {},              
        "q_index": 0,               
        "all_feedback": [],
        "all_scores": [],
        "completed_topics": [],
        "roadmap": [],
        "final_report": "",
        "current_scores": [],
        "latest_feedback": "",
        "show_feedback": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def score_color(s):
    if s >= 8:   return "#4ade80"
    if s >= 5.5: return "#c9a84c"
    return "#f87171"


def render_score_bar(score, label=""):
    pct = score * 10
    color = score_color(score)
    st.markdown(f"""
    <div class="score-wrap">
        <div class="score-label"><span>{label}</span><span style="color:{color};font-weight:500">{score:.1f}/10</span></div>
        <div class="score-bar-bg">
            <div class="score-bar-fill" style="width:{pct}%;background:{color}"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_progress():
    if not st.session_state.roadmap:
        return
    pills = []
    for t in st.session_state.roadmap:
        short = t.split(":")[0].strip()
        if t in st.session_state.completed_topics:
            pills.append(f'<span class="prog-pill prog-done">✓ {short}</span>')
        elif t == st.session_state.topic:
            pills.append(f'<span class="prog-pill prog-active">● {short}</span>')
        else:
            pills.append(f'<span class="prog-pill prog-pending">{short}</span>')
    st.markdown('<div class="progress-row">' + "".join(pills) + '</div>', unsafe_allow_html=True)



def screen_setup():
    st.markdown('<p class="hero-title">Interview<br>Prep Agent</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">AI-powered technical interview simulation</p>', unsafe_allow_html=True)

    with st.container():
        role = st.selectbox(
            "Target Role",
            options=ROLES,
            index=0,
        )

        thread_id = st.text_input(
            "Session ID",
            placeholder="e.g. alice-session-1",
            help="Unique name to track your progress across sessions",
        )

        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns([2, 1])
        with col1:
            start = st.button("Begin Interview →", type="primary", use_container_width=True)
        with col2:
            st.markdown("")

    if start:
        if not thread_id.strip():
            st.error("Please enter a session ID.")
            return

        with st.spinner("Initialising session…"):
            init_db()
            g = build_graph()
            cfg = {"configurable": {"thread_id": thread_id.strip()}}

            initial_state = {
                "role": role,
                "roadmap": [],
                "current_topic": "",
                "current_questions": [],
                "current_answers": [],
                "current_score": [],
                "history": {},
                "final_report": "",
                "feedback": [],
                "completed_this_session": [],
            }

            g.invoke(initial_state, config=cfg)

            st.session_state.graph = g
            st.session_state.config = cfg
            st.session_state.role = role
            st.session_state.thread_id = thread_id.strip()

            # Pull first interrupted state
            _advance_to_next_topic()

        st.session_state.screen = "interview"
        st.rerun()


def _advance_to_next_topic():
    g = st.session_state.graph
    cfg = st.session_state.config
    cs = g.get_state(cfg)

    if not cs.next:
        # Graph finished
        st.session_state.final_report = cs.values.get("final_report", "")
        st.session_state.screen = "results"
        return

    st.session_state.topic = cs.values.get("current_topic", "")
    st.session_state.questions = cs.values.get("current_questions", [])
    st.session_state.roadmap = cs.values.get("roadmap", [])
    st.session_state.q_index = 0
    st.session_state.answers = {}
    st.session_state.show_feedback = False
    st.session_state.latest_feedback = ""
    st.session_state.current_scores = []


def screen_interview():
    g = st.session_state.graph
    cfg = st.session_state.config

    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f'<p class="hero-title" style="font-size:1.9rem">{st.session_state.role}</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="hero-sub" style="margin-bottom:16px">session · {st.session_state.thread_id}</p>', unsafe_allow_html=True)
    with col2:
        if st.button("Quit", type="secondary"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

    render_progress()
    st.markdown('<hr>', unsafe_allow_html=True)

    
    if st.session_state.show_feedback:
        topic_short = st.session_state.topic.split(":")[0].strip()
        st.markdown(f'<span class="topic-badge">✓ {topic_short} — Complete</span>', unsafe_allow_html=True)

        avg = sum(st.session_state.current_scores) / len(st.session_state.current_scores) if st.session_state.current_scores else 0
        render_score_bar(avg, "Average Score")

        if st.session_state.current_scores:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div style="font-size:0.72rem;color:#6b6760;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:10px">Per-question scores</div>', unsafe_allow_html=True)
            cols = st.columns(min(len(st.session_state.current_scores), 5))
            for i, s in enumerate(st.session_state.current_scores):
                with cols[i % len(cols)]:
                    color = score_color(s)
                    st.markdown(f'<div style="text-align:center;background:#131417;border:1px solid #242528;border-radius:8px;padding:12px 6px"><div style="font-size:0.65rem;color:#6b6760;margin-bottom:4px">Q{i+1}</div><div style="font-size:1.1rem;color:{color};font-weight:500">{s:.1f}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("📋 Detailed Feedback", expanded=False):
            st.markdown(f'<div class="feedback-box">{st.session_state.latest_feedback}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        cs = g.get_state(cfg)
        if not cs.next:
            # Graph done — go to results
            st.session_state.final_report = cs.values.get("final_report", "")
            st.session_state.screen = "results"
            st.rerun()
        else:
            if st.button("Next Topic →", type="primary"):
                _advance_to_next_topic()
                st.rerun()
        return

    
    questions = st.session_state.questions
    if not questions:
        st.warning("No questions loaded. Please restart.")
        return

    topic = st.session_state.topic
    topic_main = topic.split(":")[0].strip() if ":" in topic else topic

    st.markdown(f'<span class="topic-badge">Topic: {topic_main}</span>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:0.75rem;color:#4a4845;margin-bottom:24px">Answer all {len(questions)} questions, then submit.</div>', unsafe_allow_html=True)

    # Show all questions with text areas
    for i, q in enumerate(questions):
        st.markdown(f'<div class="q-card"><div class="q-number">Question {i+1} of {len(questions)}</div>{q}</div>', unsafe_allow_html=True)
        st.session_state.answers[i] = st.text_area(
            f"Your answer",
            value=st.session_state.answers.get(i, ""),
            key=f"ans_{i}",
            height=100,
            label_visibility="collapsed",
            placeholder="Type your answer here…",
        )
        st.markdown("<br>", unsafe_allow_html=True)

    # Submit
    col1, col2 = st.columns([2, 1])
    with col1:
        submit = st.button("Submit All Answers →", type="primary", use_container_width=True)

    if submit:
        answers_list = [st.session_state.answers.get(i, "").strip() for i in range(len(questions))]
        blank = [i + 1 for i, a in enumerate(answers_list) if not a]
        if blank:
            st.error(f"Please answer question(s): {', '.join(map(str, blank))}")
            return

        with st.spinner("Evaluating your answers… this may take a moment."):
            g.update_state(cfg, {"current_answers": answers_list})
            g.invoke(None, config=cfg)

            cs = g.get_state(cfg)
            scores = cs.values.get("current_score", [])
            feedback_list = cs.values.get("feedback", [])
            latest_fb = feedback_list[-1] if feedback_list else ""

            st.session_state.current_scores = scores
            st.session_state.latest_feedback = latest_fb
            st.session_state.all_scores.append(scores)
            st.session_state.all_feedback.append(latest_fb)
            st.session_state.completed_topics.append(st.session_state.topic)
            st.session_state.show_feedback = True

        st.rerun()


def screen_results():
    st.markdown('<p class="hero-title" style="font-size:2rem">Session<br>Complete</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="hero-sub">Final report · {st.session_state.role}</p>', unsafe_allow_html=True)

    # Overall score summary
    all_s = [s for batch in st.session_state.all_scores for s in batch]
    if all_s:
        overall = sum(all_s) / len(all_s)
        col1, col2, col3 = st.columns(3)
        with col1:
            color = score_color(overall)
            st.markdown(f'<div class="card" style="text-align:center"><div style="font-size:0.65rem;color:#6b6760;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:8px">Overall Score</div><div style="font-size:2.4rem;color:{color};font-family:\'DM Serif Display\',serif">{overall:.1f}</div><div style="font-size:0.7rem;color:#4a4845">/10</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="card" style="text-align:center"><div style="font-size:0.65rem;color:#6b6760;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:8px">Topics Covered</div><div style="font-size:2.4rem;color:#e8e4dc;font-family:\'DM Serif Display\',serif">{len(st.session_state.completed_topics)}</div><div style="font-size:0.7rem;color:#4a4845">topics</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="card" style="text-align:center"><div style="font-size:0.65rem;color:#6b6760;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:8px">Questions Answered</div><div style="font-size:2.4rem;color:#e8e4dc;font-family:\'DM Serif Display\',serif">{len(all_s)}</div><div style="font-size:0.7rem;color:#4a4845">total</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Final report
    if st.session_state.final_report:
        st.markdown('<div class="report-container">', unsafe_allow_html=True)
        st.markdown('<div class="report-title">Performance Report</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="report-role">{st.session_state.role} · {st.session_state.thread_id}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="report-body">{st.session_state.final_report}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Start New Session", type="primary", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
    with col2:
        if st.session_state.final_report:
            st.download_button(
                "Download Report",
                data=st.session_state.final_report,
                file_name=f"interview_report_{st.session_state.role.replace(' ', '_')}.txt",
                mime="text/plain",
                use_container_width=True,
            )


def main():
    init_state()
    screen = st.session_state.screen

    if screen == "setup":
        screen_setup()
    elif screen == "interview":
        screen_interview()
    elif screen == "results":
        screen_results()


if __name__ == "__main__":
    main()