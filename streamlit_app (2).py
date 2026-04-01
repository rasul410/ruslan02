"""
Sleep Routine & Morning Alertness Survey
Fundamentals of Programming - 4BUIS008C
Streamlit Web Version — Improved & Colorful
"""

import streamlit as st
import datetime
import json
import csv
import os
import re
import io

# ─────────────────────────────────────────────
# VARIABLE TYPES (covers all 10 required types)
# ─────────────────────────────────────────────
SURVEY_TITLE: str = "Sleep Routine & Morning Alertness Survey"   # str
MAX_SCORE: int = 45                                               # int
PASSING_THRESHOLD: float = 0.5                                    # float
QUESTIONS_FILE: str = "questions.json"
DEBUG_MODE: bool = False                                          # bool

OPTIONS: tuple = ("Never", "Rarely", "Often", "Very often")      # tuple
SCORE_RANGE: range = range(0, MAX_SCORE + 1)                     # range

PSYCHOLOGICAL_STATES: dict = {                                    # dict
    (0, 7):  ("Excellent Sleep Routine", "🌟", "Your sleep habits are outstanding. Keep it up!", "#00b894", "#d4edda"),
    (8, 15): ("Good Sleep Routine", "✅", "Mostly healthy habits with minor room for improvement.", "#00cec9", "#d1ecf1"),
    (16, 22):("Moderate Consistency", "⚖️", "Some inconsistencies; small adjustments recommended.", "#fdcb6e", "#fff3cd"),
    (23, 30):("Poor Sleep Habits", "⚠️", "Noticeable disruptions; consider a bedtime routine.", "#e17055", "#fde8e3"),
    (31, 37):("Significant Sleep Issues", "🔴", "Sleep quality is suffering; seek guidance.", "#d63031", "#f8d7da"),
    (38, 45):("Severe Sleep Disruption", "🚨", "Serious impact on health; professional help advised.", "#6c5ce7", "#e8e3fb"),
}

ALLOWED_SAVE_FORMATS: set = {"txt", "csv", "json"}               # set
FROZEN_FORMATS: frozenset = frozenset({"txt", "csv", "json"})    # frozenset

HARDCODED_QUESTIONS: list = [                                     # list
    {"q": "Do you go to bed at the same time every night?",      "reverse": True},
    {"q": "Do you wake up at the same time every morning?",      "reverse": True},
    {"q": "Do you feel sleepy during the day?",                  "reverse": False},
    {"q": "Do you use your phone or screen before sleep?",       "reverse": False},
    {"q": "Do you fall asleep within 20 minutes of lying down?", "reverse": True},
    {"q": "Do you wake up during the night?",                    "reverse": False},
    {"q": "Do you feel refreshed when you wake up?",             "reverse": True},
    {"q": "Do you hit the snooze button multiple times?",        "reverse": False},
    {"q": "Do you feel alert within 30 minutes after waking?",   "reverse": True},
    {"q": "Do you struggle to get out of bed?",                  "reverse": False},
    {"q": "Do you drink caffeine in the 6 hours before bed?",    "reverse": False},
    {"q": "Do you have a consistent bedtime routine?",           "reverse": True},
    {"q": "Do you feel mentally foggy in the morning?",          "reverse": False},
    {"q": "Do you wake up naturally before your alarm?",         "reverse": True},
    {"q": "Do you feel tired even after 7-8 hours of sleep?",   "reverse": False},
]


# ─────────────────────────────────────────────
# CLASS (required by coursework spec)
# ─────────────────────────────────────────────
class SurveyResult:
    """Holds a completed survey result and provides utility methods."""

    def __init__(self, name: str, dob: str, student_id: str, score: int,
                 state_name: str, description: str, answers: list):
        self.name: str = name
        self.dob: str = dob
        self.student_id: str = student_id
        self.score: int = score
        self.max_score: int = MAX_SCORE
        self.state_name: str = state_name
        self.description: str = description
        self.answers: list = answers
        self.date: str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def percentage(self) -> float:
        return round((self.score / self.max_score) * 100, 1)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "dob": self.dob,
            "student_id": self.student_id,
            "score": self.score,
            "max_score": self.max_score,
            "percentage": self.percentage(),
            "state": self.state_name,
            "description": self.description,
            "date": self.date,
        }


# ─────────────────────────────────────────────
# FUNCTIONS
# ─────────────────────────────────────────────

def validate_name(name: str) -> bool:
    """Validates name using for loop (required) and regex."""
    if not name or not name.strip():
        return False
    # for loop for validation (required criterion)
    for char in name:
        if char.isdigit():
            return False
    allowed_pattern = re.compile(r"^[a-zA-Z\s'\-]+$")
    return bool(allowed_pattern.match(name))


def validate_student_id(sid: str) -> bool:
    """Validates student ID using for loop — only digits allowed."""
    if not sid or not sid.strip():
        return False
    # for loop for validation (required criterion)
    for char in sid:
        if not char.isdigit():
            return False
    return True


def validate_name_while(name: str) -> tuple:
    """
    Validates name using a while loop (required criterion).
    Returns (is_valid: bool, error_message: str).
    """
    if not name or not name.strip():
        return False, "Name cannot be empty."
    i: int = 0
    cleaned: str = name.strip()
    # while loop for validation (required criterion)
    while i < len(cleaned):
        ch = cleaned[i]
        if ch.isdigit():
            return False, f"Name must not contain digits. Found '{ch}'."
        if ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ '-":
            return False, f"Invalid character '{ch}' in name."
        i += 1
    return True, ""


def validate_student_id_while(sid: str) -> tuple:
    """
    Validates student ID using a while loop (required criterion).
    Returns (is_valid: bool, error_message: str).
    """
    if not sid or not sid.strip():
        return False, "Student ID cannot be empty."
    idx: int = 0
    cleaned: str = sid.strip()
    while idx < len(cleaned):
        if not cleaned[idx].isdigit():
            return False, f"Student ID must contain digits only. Found '{cleaned[idx]}'."
        idx += 1
    return True, ""


def get_psychological_state(score: int) -> tuple:
    """Returns psychological state info based on the total score."""
    for (low, high), info in PSYCHOLOGICAL_STATES.items():
        if low <= score <= high:
            return info
    return ("Unknown", "❓", "Could not determine state.", "#555", "#eee")


def load_questions_from_file(filepath: str) -> list:
    """Loads survey questions from a JSON file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return HARDCODED_QUESTIONS


def calculate_score(answers: list, questions: list) -> int:
    """Calculates total score from answers."""
    total: int = 0
    for i, answer in enumerate(answers):
        pts = OPTIONS.index(answer)
        if questions[i].get("reverse", False):
            pts = 3 - pts
        total += pts
    return total


def generate_result_file(record: dict, fmt: str) -> bytes:
    """Generates file content as bytes for download."""
    fmt = fmt.lower()
    if fmt == "json":
        return json.dumps([record], indent=4, ensure_ascii=False).encode("utf-8")
    elif fmt == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=record.keys())
        writer.writeheader()
        writer.writerow(record)
        return output.getvalue().encode("utf-8")
    elif fmt == "txt":
        lines = ["=" * 50 + "\n", f"  {SURVEY_TITLE}\n", "=" * 50 + "\n"]
        for key, value in record.items():
            lines.append(f"{key.replace('_',' ').title()}: {value}\n")
        lines.append("=" * 50 + "\n")
        return "".join(lines).encode("utf-8")
    return b""


# ─────────────────────────────────────────────
# PAGE CONFIG & GLOBAL CSS
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="💤 Sleep Survey",
    page_icon="🌙",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
}

/* ── Hero banner ── */
.hero-banner {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    border-radius: 20px;
    padding: 2.5rem 2rem 2rem;
    text-align: center;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: "";
    position: absolute;
    top: -60px; left: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, #a855f7 0%, transparent 70%);
    opacity: 0.35;
}
.hero-banner::after {
    content: "";
    position: absolute;
    bottom: -40px; right: -40px;
    width: 180px; height: 180px;
    background: radial-gradient(circle, #06b6d4 0%, transparent 70%);
    opacity: 0.35;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: #fff;
    margin: 0;
    letter-spacing: -0.5px;
    position: relative; z-index: 1;
}
.hero-sub {
    color: #a5b4fc;
    font-size: 1rem;
    margin-top: 0.4rem;
    position: relative; z-index: 1;
}
.star-row {
    font-size: 1.6rem;
    margin-bottom: 0.5rem;
    position: relative; z-index: 1;
    letter-spacing: 6px;
}

/* ── Stat pills in hero ── */
.stat-row {
    display: flex;
    justify-content: center;
    gap: 12px;
    flex-wrap: wrap;
    margin-top: 1.2rem;
    position: relative; z-index: 1;
}
.stat-pill {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 50px;
    padding: 5px 16px;
    color: #e0e7ff;
    font-size: 0.82rem;
    font-weight: 600;
}

/* ── Section cards ── */
.section-card {
    background: linear-gradient(135deg, #667eea22, #764ba222);
    border: 1px solid #7c3aed33;
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.section-header {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #7c3aed;
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ── Question cards ── */
.q-card {
    background: linear-gradient(135deg, #f8faff, #f0f4ff);
    border: 1px solid #c7d2fe;
    border-left: 4px solid #6366f1;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.q-number {
    font-size: 0.75rem;
    font-weight: 800;
    color: #6366f1;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.q-text {
    font-size: 1rem;
    font-weight: 600;
    color: #1e1b4b;
    margin-top: 2px;
}

/* ── Result box ── */
.result-hero {
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    margin: 1rem 0;
}
.result-emoji { font-size: 3.5rem; margin-bottom: 0.5rem; }
.result-score { font-size: 3.2rem; font-weight: 900; font-family: 'Space Grotesk', sans-serif; }
.result-label { font-size: 1.3rem; font-weight: 700; margin: 0.3rem 0; }
.result-desc  { font-size: 0.95rem; opacity: 0.85; }

/* ── Tips grid ── */
.tips-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 1rem 0;
}
.tip-card {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 12px;
    padding: 0.8rem 1rem;
    font-size: 0.88rem;
    color: #14532d;
}
.tip-icon { font-size: 1.2rem; margin-bottom: 4px; }

/* ── Validation badge ── */
.val-ok  { color: #16a34a; font-size: 0.82rem; font-weight: 600; }
.val-err { color: #dc2626; font-size: 0.82rem; font-weight: 600; }

/* ── Sleep image strip ── */
.img-strip {
    display: flex;
    gap: 10px;
    margin: 1rem 0;
    justify-content: center;
}
.sleep-img {
    border-radius: 12px;
    object-fit: cover;
    flex: 1;
    min-width: 0;
    max-height: 130px;
    width: 100%;
}

/* ── Progress bar ── */
.prog-wrap {
    background: #e0e7ff;
    border-radius: 50px;
    height: 14px;
    overflow: hidden;
    margin: 0.5rem 0;
}
.prog-fill {
    height: 100%;
    border-radius: 50px;
    transition: width 0.6s ease;
    background: linear-gradient(90deg, #6366f1, #8b5cf6, #a855f7);
}

/* ── Download buttons ── */
.dl-row { display: flex; gap: 10px; margin-top: 1rem; }

/* ── Tab styling ── */
[data-baseweb="tab"] { font-weight: 700 !important; }

/* ── Streamlit radio horizontal fix ── */
div[data-testid="stHorizontalBlock"] { align-items: center; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HERO BANNER
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="star-row">🌙 ⭐ 💤</div>
    <div class="hero-title">Sleep Routine Survey</div>
    <div class="hero-sub">Fundamentals of Programming — 4BUIS008C</div>
    <div class="stat-row">
        <span class="stat-pill">📋 15 Questions</span>
        <span class="stat-pill">🧠 6 Sleep States</span>
        <span class="stat-pill">💾 3 Export Formats</span>
        <span class="stat-pill">⚡ Instant Results</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Sleep imagery (Unsplash free photos) ──
st.markdown("""
<div class="img-strip">
    <img class="sleep-img" src="https://images.unsplash.com/photo-1541781774459-bb2af2f05b55?w=400&q=80" alt="sleeping person"/>
    <img class="sleep-img" src="https://images.unsplash.com/photo-1520206183501-b80df61043c2?w=400&q=80" alt="morning alarm"/>
    <img class="sleep-img" src="https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=400&q=80" alt="calm night"/>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2 = st.tabs(["📋 Take the Survey", "📂 View Previous Results"])


# ══════════════════════════════════════════════
# TAB 1 — NEW SURVEY
# ══════════════════════════════════════════════
with tab1:

    # ── Question source ──
    st.markdown('<div class="section-card"><div class="section-header">⚙️ Question Source</div>', unsafe_allow_html=True)
    q_source = st.radio(
        "Load questions from:",
        ["📝 Built-in questions", f"📁 External file ({QUESTIONS_FILE})"],
        horizontal=True
    )
    if "External" in q_source:
        questions = load_questions_from_file(QUESTIONS_FILE)
        st.success(f"✅ Loaded {len(questions)} questions from `{QUESTIONS_FILE}`")
    else:
        questions = HARDCODED_QUESTIONS
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Personal info ──
    st.markdown('<div class="section-card"><div class="section-header">👤 Personal Information</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        name = st.text_input("Full Name", placeholder="e.g. John Smith, O'Connor")
    with col_b:
        sid = st.text_input("Student ID", placeholder="Digits only, e.g. 123456")

    # Date of birth — three separate dropdowns (day / month / year)
    st.markdown("**Date of Birth**")
    dcol1, dcol2, dcol3 = st.columns(3)
    with dcol1:
        dob_day = st.selectbox("Day", options=[""] + [str(d).zfill(2) for d in range(1, 32)], key="dob_day")
    with dcol2:
        months = ["", "01 — January", "02 — February", "03 — March",
                  "04 — April", "05 — May", "06 — June",
                  "07 — July", "08 — August", "09 — September",
                  "10 — October", "11 — November", "12 — December"]
        dob_month = st.selectbox("Month", options=months, key="dob_month")
    with dcol3:
        current_year = datetime.datetime.now().year
        dob_year = st.selectbox("Year", options=[""] + [str(y) for y in range(current_year - 80, current_year - 10)], key="dob_year")

    # Assemble & validate DOB
    dob = ""
    dob_valid = False
    if dob_day and dob_month and dob_year:
        month_num = dob_month.split(" — ")[0]
        dob = f"{dob_day}-{month_num}-{dob_year}"
        try:
            datetime.datetime.strptime(dob, "%d-%m-%Y")
            dob_valid = True
            st.markdown(f'<div class="val-ok">✔ Date selected: {dob}</div>', unsafe_allow_html=True)
        except ValueError:
            st.error("⚠️ Invalid date (e.g. 31 February). Please fix.")
    elif dob_day or dob_month or dob_year:
        st.warning("Please complete all three date fields.")

    # Live validation feedback using while-loop validator
    if name:
        name_ok, name_err = validate_name_while(name)
        if name_ok:
            st.markdown('<div class="val-ok">✔ Name looks good</div>', unsafe_allow_html=True)
        else:
            st.error(f"⚠️ {name_err}")
    else:
        name_ok = False

    if sid:
        sid_ok, sid_err = validate_student_id_while(sid)
        if sid_ok:
            st.markdown('<div class="val-ok">✔ Student ID looks good</div>', unsafe_allow_html=True)
        else:
            st.error(f"⚠️ {sid_err}")
    else:
        sid_ok = False

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Survey questions ──
    st.markdown('<div class="section-header" style="margin-top:1rem;">📋 Survey Questions</div>', unsafe_allow_html=True)

    # Colour palette for question cards (cycles)
    q_colors = [
        ("#ede9fe", "#7c3aed"), ("#e0f2fe", "#0369a1"), ("#fef3c7", "#d97706"),
        ("#fce7f3", "#be185d"), ("#dcfce7", "#15803d"), ("#fee2e2", "#dc2626"),
    ]

    answers = []
    all_answered = True

    for i, q in enumerate(questions):
        bg, accent = q_colors[i % len(q_colors)]
        st.markdown(f"""
        <div style="background:{bg}; border-left: 4px solid {accent};
                    border-radius: 12px; padding: 0.9rem 1.1rem; margin-bottom: 0.7rem;">
            <div style="font-size:0.72rem; font-weight:800; color:{accent};
                        text-transform:uppercase; letter-spacing:1px;">Question {i+1}</div>
            <div style="font-size:0.98rem; font-weight:700; color:#1e1b4b; margin-top:2px;">{q['q']}</div>
        </div>
        """, unsafe_allow_html=True)
        choice = st.radio(
            f"q{i+1}",
            list(OPTIONS),
            key=f"q_{i}",
            horizontal=True,
            index=None,
            label_visibility="collapsed"
        )
        if choice is None:
            all_answered = False
        answers.append(choice)

    # ── Progress indicator ──
    answered_count = sum(1 for a in answers if a is not None)
    pct_done = int((answered_count / len(questions)) * 100)
    st.markdown(f"""
    <div style="margin: 1rem 0 0.3rem; font-size: 0.85rem; font-weight: 600; color: #6366f1;">
        Progress: {answered_count}/{len(questions)} questions answered
    </div>
    <div class="prog-wrap">
        <div class="prog-fill" style="width:{pct_done}%"></div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Submit ──
    if st.button("🚀 Submit Survey", type="primary", use_container_width=True):
        errors = []

        if not name or not validate_name_while(name)[0]:
            errors.append("Please enter a valid full name (letters, spaces, hyphens, apostrophes only).")
        if not dob_valid:
            errors.append("Please select a valid date of birth.")
        if not sid or not validate_student_id_while(sid)[0]:
            errors.append("Please enter a valid student ID (digits only).")
        if not all_answered:
            errors.append(f"Please answer all {len(questions)} questions ({len(questions) - answered_count} remaining).")

        if errors:
            for e in errors:
                st.error(f"⚠️ {e}")
        else:
            score = calculate_score(answers, questions)
            state_name, emoji, description, color, bg_color = get_psychological_state(score)
            pct = round((score / MAX_SCORE) * 100)

            result = SurveyResult(name, dob, sid, score, state_name, description, list(answers))

            st.success("✅ Survey completed successfully!")

            st.markdown(f"""
            <div class="result-hero" style="background: linear-gradient(135deg, {color}22, {color}44);
                         border: 2px solid {color};">
                <div class="result-emoji">{emoji}</div>
                <div class="result-score" style="color:{color};">{score} / {MAX_SCORE}</div>
                <div class="result-label" style="color:{color};">{state_name}</div>
                <div class="result-desc">{description}</div>
                <div style="margin-top:0.8rem; font-size:0.85rem; color:#555;">
                    Score percentile: <strong>{pct}%</strong> of maximum possible score
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Progress bar
            st.markdown(f"""
            <div class="prog-wrap" style="height:18px; margin-top:0.5rem;">
                <div class="prog-fill" style="width:{pct}%; background: linear-gradient(90deg, {color}, {color}aa);"></div>
            </div>
            """, unsafe_allow_html=True)

            # Sleep tips
            st.markdown("""
            <div style="font-family:'Space Grotesk',sans-serif; font-size:1rem;
                        font-weight:600; margin: 1.2rem 0 0.5rem; color:#1e1b4b;">
                💡 General Sleep Tips
            </div>
            <div class="tips-grid">
                <div class="tip-card"><div class="tip-icon">🕙</div>Stick to a consistent sleep schedule every day.</div>
                <div class="tip-card"><div class="tip-icon">📵</div>Avoid screens 1 hour before bedtime.</div>
                <div class="tip-card"><div class="tip-icon">☕</div>Cut caffeine intake 6+ hours before bed.</div>
                <div class="tip-card"><div class="tip-icon">🌡️</div>Keep your bedroom cool, dark, and quiet.</div>
            </div>
            """, unsafe_allow_html=True)

            # Save / Download
            st.divider()
            st.markdown('<div class="section-header">💾 Download Your Results</div>', unsafe_allow_html=True)
            record = result.to_dict()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.download_button("⬇️ JSON", data=generate_result_file(record, "json"),
                                   file_name="sleep_results.json", mime="application/json",
                                   use_container_width=True)
            with col2:
                st.download_button("⬇️ CSV", data=generate_result_file(record, "csv"),
                                   file_name="sleep_results.csv", mime="text/csv",
                                   use_container_width=True)
            with col3:
                st.download_button("⬇️ TXT", data=generate_result_file(record, "txt"),
                                   file_name="sleep_results.txt", mime="text/plain",
                                   use_container_width=True)


# ══════════════════════════════════════════════
# TAB 2 — PREVIOUS RESULTS
# ══════════════════════════════════════════════
with tab2:
    st.markdown("""
    <div class="hero-banner" style="padding: 1.5rem; margin-bottom: 1rem;">
        <div style="font-size: 1.8rem;">📂</div>
        <div style="font-family:'Space Grotesk',sans-serif; font-size: 1.2rem;
                    font-weight: 700; color: #fff;">View Previous Results</div>
        <div style="color: #a5b4fc; font-size: 0.9rem; margin-top: 4px;">
            Upload a previously saved results file to view it here.
        </div>
    </div>
    """, unsafe_allow_html=True)

    fmt_choice = st.selectbox("File format", ["JSON", "CSV", "TXT"])
    uploaded = st.file_uploader(
        f"Upload your results file (.{fmt_choice.lower()})",
        type=[fmt_choice.lower()]
    )

    if uploaded:
        fmt = fmt_choice.lower()
        try:
            if fmt == "json":
                records = json.load(uploaded)
                if not isinstance(records, list):
                    records = [records]
                st.success(f"Found {len(records)} result(s).")
                for i, r in enumerate(records, 1):
                    score_val = r.get('score', 0)
                    state_val = r.get('state', 'Unknown')
                    with st.expander(f"Result #{i} — {r.get('name','?')} | Score: {score_val}/{r.get('max_score', MAX_SCORE)}"):
                        c1, c2 = st.columns(2)
                        for j, (k, v) in enumerate(r.items()):
                            if j % 2 == 0:
                                c1.write(f"**{k.replace('_',' ').title()}:** {v}")
                            else:
                                c2.write(f"**{k.replace('_',' ').title()}:** {v}")

            elif fmt == "csv":
                content = uploaded.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(content))
                records = list(reader)
                st.success(f"Found {len(records)} result(s).")
                for i, r in enumerate(records, 1):
                    with st.expander(f"Result #{i} — {r.get('name','?')} | Score: {r.get('score','?')}"):
                        c1, c2 = st.columns(2)
                        for j, (k, v) in enumerate(r.items()):
                            if j % 2 == 0:
                                c1.write(f"**{k.replace('_',' ').title()}:** {v}")
                            else:
                                c2.write(f"**{k.replace('_',' ').title()}:** {v}")

            elif fmt == "txt":
                content = uploaded.read().decode("utf-8")
                st.code(content, language=None)

        except Exception as e:
            st.error(f"Could not read file: {e}")
    else:
        st.info("⬆️ Upload a previously saved results file (JSON, CSV, or TXT) to view it here.")

    # ── Sleep facts sidebar ──
    st.divider()
    st.markdown('<div class="section-header">🌙 Sleep Facts</div>', unsafe_allow_html=True)
    facts = [
        ("😴", "Adults need **7–9 hours** of sleep per night for optimal health."),
        ("🧠", "Sleep helps **consolidate memories** and process emotions."),
        ("⏰", "A consistent **sleep schedule** is the #1 predictor of sleep quality."),
        ("📱", "Blue light from screens **delays melatonin** production by up to 3 hours."),
        ("☕", "Caffeine has a **half-life of ~6 hours** — a 3 PM coffee still affects midnight."),
    ]
    for icon, fact in facts:
        st.markdown(f"""
        <div style="background: #f8faff; border: 1px solid #c7d2fe; border-radius: 10px;
                    padding: 0.7rem 1rem; margin-bottom: 0.5rem; font-size: 0.9rem; color: #1e1b4b;">
            {icon} {fact}
        </div>
        """, unsafe_allow_html=True)
