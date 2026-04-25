import streamlit as st
import random
import time

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Plant Fault Detective",
    page_icon="🔍",
    layout="centered",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .stApp { background-color: #0f1117; color: #e0e0e0; }

    .game-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem;
    }
    .game-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #f0a500;
        letter-spacing: 1px;
    }
    .game-subtitle {
        font-size: 1rem;
        color: #888;
        margin-top: 4px;
    }

    .symptom-box {
        background: #1a1d27;
        border: 1px solid #f0a50055;
        border-left: 4px solid #f0a500;
        border-radius: 10px;
        padding: 1.1rem 1.4rem;
        margin: 1rem 0;
    }
    .symptom-title {
        font-size: 0.75rem;
        color: #f0a500;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 6px;
    }
    .symptom-text {
        font-size: 1rem;
        color: #e0e0e0;
        line-height: 1.6;
    }

    .score-row {
        display: flex;
        gap: 12px;
        justify-content: center;
        margin: 0.8rem 0;
    }
    .score-chip {
        background: #1a1d27;
        border: 1px solid #2a2d3a;
        border-radius: 20px;
        padding: 6px 18px;
        font-size: 0.85rem;
        color: #ccc;
    }
    .score-chip span {
        color: #f0a500;
        font-weight: 700;
    }

    .qa-entry {
        background: #1a1d27;
        border-radius: 8px;
        padding: 0.7rem 1rem;
        margin: 5px 0;
        border-left: 3px solid #2a2d3a;
        font-size: 0.9rem;
    }
    .qa-yes { border-left-color: #2ecc71; }
    .qa-no  { border-left-color: #e74c3c; }
    .qa-q   { color: #aaa; }
    .qa-a   { font-weight: 600; }
    .qa-yes .qa-a { color: #2ecc71; }
    .qa-no  .qa-a { color: #e74c3c; }

    .result-win {
        text-align: center;
        background: linear-gradient(135deg, #1a2a1a, #1a1d27);
        border: 1px solid #2ecc71;
        border-radius: 14px;
        padding: 2rem;
        margin: 1rem 0;
    }
    .result-lose {
        text-align: center;
        background: linear-gradient(135deg, #2a1a1a, #1a1d27);
        border: 1px solid #e74c3c;
        border-radius: 14px;
        padding: 2rem;
        margin: 1rem 0;
    }
    .result-icon { font-size: 3rem; }
    .result-title { font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0; }
    .result-sub { color: #aaa; font-size: 0.95rem; }

    .rank-badge {
        display: inline-block;
        padding: 6px 20px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1rem;
        margin: 0.8rem 0;
    }
    .rank-s  { background: #f0a500; color: #000; }
    .rank-a  { background: #2ecc71; color: #000; }
    .rank-b  { background: #3498db; color: #fff; }
    .rank-c  { background: #9b59b6; color: #fff; }
    .rank-d  { background: #e74c3c; color: #fff; }

    .hint-box {
        background: #1e1a10;
        border: 1px solid #f0a50044;
        border-radius: 8px;
        padding: 0.7rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.88rem;
        color: #d4a000;
    }

    .category-badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }
    .cat-mechanical  { background: #2a1a0a; color: #f0a500; border: 1px solid #f0a50055; }
    .cat-process     { background: #0a1a2a; color: #3498db; border: 1px solid #3498db55; }
    .cat-thermal     { background: #1a0a0a; color: #e74c3c; border: 1px solid #e74c3c55; }
    .cat-electrical  { background: #1a1a0a; color: #f1c40f; border: 1px solid #f1c40f55; }

    div[data-testid="stButton"] button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }

    .section-header {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #555;
        font-weight: 600;
        margin: 1.2rem 0 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  FAULT DATABASE
# ─────────────────────────────────────────────
FAULTS = [
    {
        "name": "Heat Exchanger Fouling",
        "category": "thermal",
        "emoji": "🔥",
        "symptom": "Outlet temperature of the cold stream has dropped by 15°C over the past week. Flow rates are unchanged. Pressure drop across the exchanger has increased by 40%.",
        "hints": [
            "This fault develops gradually over weeks/months",
            "It directly increases thermal resistance",
            "Cleaning (hydroblasting or chemical) is the typical fix"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": False,
            "has pressure drop across the equipment increased?": True,
            "is the fault related to heat transfer performance?": True,
            "did the fault occur suddenly?": False,
            "is a pump involved in this fault?": False,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": True,
            "would cleaning the equipment fix the problem?": True,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": True,
            "has temperature difference across the equipment decreased?": True,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Centrifugal Pump Failure",
        "category": "mechanical",
        "emoji": "⚙️",
        "symptom": "Flow in the process line has dropped to near zero. The pump motor is drawing much lower current than normal. Suction pressure looks fine. Discharge pressure is very low.",
        "hints": [
            "The motor is running but something is wrong inside the pump",
            "Check the rotating element",
            "A loud noise may have been reported before failure"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": True,
            "has pressure drop across the equipment increased?": False,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": True,
            "is a pump involved in this fault?": True,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Stuck Control Valve (Closed)",
        "category": "mechanical",
        "emoji": "🚧",
        "symptom": "Flow controller output is at 80% but actual flow measured by the flow meter is nearly zero. Upstream pressure is high and rising. Downstream pressure is very low.",
        "hints": [
            "The controller is sending a signal but nothing is responding",
            "Check the instrument air supply or actuator",
            "The valve stem may be seized"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": True,
            "has pressure drop across the equipment increased?": True,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": True,
            "is a pump involved in this fault?": False,
            "is a valve involved?": True,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": False,
            "is a control valve involved?": True,
        }
    },
    {
        "name": "Tube Leak in Heat Exchanger",
        "category": "process",
        "emoji": "💧",
        "symptom": "The low-pressure cold water stream shows contamination from the high-pressure process fluid. Outlet flow on the hot side is slightly higher than inlet. Shell side pressure is dropping slowly.",
        "hints": [
            "Two streams that should stay separate are mixing",
            "This is a containment issue",
            "Tube plugging or full bundle replacement may be needed"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": False,
            "has pressure drop across the equipment increased?": False,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": False,
            "is a pump involved in this fault?": False,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": True,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Pump Cavitation",
        "category": "mechanical",
        "emoji": "🌊",
        "symptom": "Pump is vibrating heavily and making a rattling/crackling noise. Flow is erratic and fluctuating. Discharge pressure is unstable. The pump suction line temperature is near fluid boiling point.",
        "hints": [
            "The fluid is changing phase at the wrong location",
            "Check NPSH available vs required",
            "Increasing suction pressure or reducing temperature helps"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": True,
            "has pressure drop across the equipment increased?": False,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": False,
            "is a pump involved in this fault?": True,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Cooling Water Failure",
        "category": "process",
        "emoji": "❄️",
        "symptom": "Cooling water supply pressure has dropped to near zero. Multiple heat exchangers on the cooling water loop are showing rising hot-side outlet temperatures. Cooling tower level is normal.",
        "hints": [
            "This affects ALL cooling water consumers at once",
            "It is a utility system failure, not a single equipment fault",
            "Check the cooling water pump and supply header"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": True,
            "has pressure drop across the equipment increased?": False,
            "is the fault related to heat transfer performance?": True,
            "did the fault occur suddenly?": True,
            "is a pump involved in this fault?": True,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": True,
            "is the problem on the shell side or tube side (not both)?": True,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Motor Overload Trip",
        "category": "electrical",
        "emoji": "⚡",
        "symptom": "The agitator in the reactor has stopped. The motor control panel shows an overload trip alarm. Process fluid viscosity was recently increased after a feed change. The motor was running hot.",
        "hints": [
            "The motor was drawing too much current",
            "The load on the motor increased beyond its rated capacity",
            "Check if a reset is possible after fixing the root cause"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": True,
            "has pressure drop across the equipment increased?": False,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": True,
            "is a pump involved in this fault?": False,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": True,
            "is flow rate normal?": True,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": False,
            "is a control valve involved?": False,
        }
    },
    {
        "name": "Column Flooding",
        "category": "process",
        "emoji": "🌪️",
        "symptom": "Pressure drop across the distillation column has spiked dramatically. Top product is off-spec (too heavy). Differential pressure across trays is very high. Liquid is backing up into the overhead condenser.",
        "hints": [
            "Vapour velocity is too high for the liquid to flow down normally",
            "Reduce vapour load (reduce reboiler duty or feed rate)",
            "This is a hydraulic limit of the column internals"
        ],
        "questions": {
            "is the fault mechanical (moving parts involved)?": False,
            "has pressure drop across the equipment increased?": True,
            "is the fault related to heat transfer performance?": False,
            "did the fault occur suddenly?": False,
            "is a pump involved in this fault?": False,
            "is a valve involved?": False,
            "does the fault involve fluid leakage outside the system?": False,
            "is the fault caused by deposits building up on a surface?": False,
            "would cleaning the equipment fix the problem?": False,
            "is electricity involved in this fault?": False,
            "is flow rate normal?": False,
            "has temperature difference across the equipment decreased?": False,
            "is the problem on the shell side or tube side (not both)?": False,
            "does the fault worsen over time without intervention?": True,
            "is a control valve involved?": False,
        }
    },
]

QUESTIONS = [
    "is the fault mechanical (moving parts involved)?",
    "has pressure drop across the equipment increased?",
    "is the fault related to heat transfer performance?",
    "did the fault occur suddenly?",
    "is a pump involved in this fault?",
    "is a valve involved?",
    "does the fault involve fluid leakage outside the system?",
    "is the fault caused by deposits building up on a surface?",
    "would cleaning the equipment fix the problem?",
    "is electricity involved in this fault?",
    "is flow rate normal?",
    "has temperature difference across the equipment decreased?",
    "is the problem on the shell side or tube side (not both)?",
    "does the fault worsen over time without intervention?",
    "is a control valve involved?",
]

MAX_QUESTIONS = 10
CATEGORY_COLORS = {
    "mechanical": "cat-mechanical",
    "process": "cat-process",
    "thermal": "cat-thermal",
    "electrical": "cat-electrical",
}

def get_rank(questions_used, won):
    if not won:
        return "D", "rank-d", "Better luck next time, trainee!"
    if questions_used <= 3:
        return "S", "rank-s", "Master Detective — flawless diagnosis!"
    elif questions_used <= 5:
        return "A", "rank-a", "Senior Engineer — excellent work!"
    elif questions_used <= 7:
        return "B", "rank-b", "Process Engineer — solid diagnosis!"
    elif questions_used <= 9:
        return "C", "rank-c", "Graduate Trainee — keep practicing!"
    else:
        return "D", "rank-d", "Apprentice — review your ChemE fundamentals!"

def init_game():
    fault = random.choice(FAULTS)
    st.session_state.fault = fault
    st.session_state.remaining_questions = [q for q in QUESTIONS if q in fault["questions"]]
    random.shuffle(st.session_state.remaining_questions)
    st.session_state.asked = []
    st.session_state.game_over = False
    st.session_state.won = False
    st.session_state.guess = ""
    st.session_state.hint_used = 0
    st.session_state.started = True
    st.session_state.show_guess_input = False

# ─────────────────────────────────────────────
#  SESSION STATE INIT
# ─────────────────────────────────────────────
if "started" not in st.session_state:
    st.session_state.started = False
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "asked" not in st.session_state:
    st.session_state.asked = []
if "hint_used" not in st.session_state:
    st.session_state.hint_used = 0
if "show_guess_input" not in st.session_state:
    st.session_state.show_guess_input = False

# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="game-header">
    <div class="game-title">🔍 Plant Fault Detective</div>
    <div class="game-subtitle">Diagnose the fault · Ask smart questions · Save the plant</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  START SCREEN
# ─────────────────────────────────────────────
if not st.session_state.started:
    st.markdown("---")
    st.markdown("""
    ### How to play
    - A random **plant fault** will appear with symptoms observed by operators
    - Ask **yes/no diagnostic questions** to narrow down the fault
    - You have a maximum of **10 questions**
    - The **fewer questions you use**, the higher your rank
    - When confident, **make your guess** to win!

    | Questions Used | Rank |
    |---|---|
    | 1–3 | S — Master Detective |
    | 4–5 | A — Senior Engineer |
    | 6–7 | B — Process Engineer |
    | 8–9 | C — Graduate Trainee |
    | 10   | D — Apprentice |
    """)
    st.markdown("---")
    if st.button("🚨  Start Investigation", use_container_width=True):
        init_game()
        st.rerun()
    st.stop()

# ─────────────────────────────────────────────
#  ACTIVE GAME
# ─────────────────────────────────────────────
fault = st.session_state.fault
questions_used = len(st.session_state.asked)
questions_left = MAX_QUESTIONS - questions_used

# Score row
cat_class = CATEGORY_COLORS.get(fault["category"], "cat-process")
st.markdown(f"""
<div class="score-row">
    <div class="score-chip">Questions used: <span>{questions_used}</span></div>
    <div class="score-chip">Remaining: <span>{questions_left}</span></div>
    <div class="score-chip">Hints: <span>{st.session_state.hint_used}/3</span></div>
</div>
""", unsafe_allow_html=True)

# Symptom box
st.markdown(f"""
<div class="symptom-box">
    <div class="symptom-title">⚠️ Operator Report — Symptoms Observed</div>
    <div class="symptom-text">{fault["symptom"]}</div>
</div>
""", unsafe_allow_html=True)

# ─── GAME OVER ───────────────────────────────
if st.session_state.game_over:
    won = st.session_state.won
    rank, rank_class, rank_msg = get_rank(questions_used, won)

    if won:
        st.markdown(f"""
        <div class="result-win">
            <div class="result-icon">🏆</div>
            <div class="result-title" style="color:#2ecc71">Correct! Fault Identified!</div>
            <div class="result-sub">The fault was: <strong style="color:#fff">{fault['emoji']} {fault['name']}</strong></div>
            <div style="margin:12px 0">
                <span class="rank-badge {rank_class}">RANK {rank}</span>
            </div>
            <div class="result-sub">{rank_msg}</div>
            <div class="result-sub" style="margin-top:8px">Diagnosed in <strong style="color:#fff">{questions_used}</strong> question(s)</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="result-lose">
            <div class="result-icon">💀</div>
            <div class="result-title" style="color:#e74c3c">Wrong Diagnosis!</div>
            <div class="result-sub">The actual fault was: <strong style="color:#fff">{fault['emoji']} {fault['name']}</strong></div>
            <div style="margin:12px 0">
                <span class="rank-badge rank-d">RANK D</span>
            </div>
            <div class="result-sub">Study this fault and try again!</div>
        </div>
        """, unsafe_allow_html=True)

    # Reveal explanation
    with st.expander("📖 Fault Explanation & Key Clues", expanded=True):
        st.markdown(f"**{fault['emoji']} {fault['name']}**")
        st.markdown(f"**Category:** `{fault['category'].upper()}`")
        st.markdown("**Key diagnostic clues:**")
        for h in fault["hints"]:
            st.markdown(f"- {h}")
        if st.session_state.asked:
            st.markdown("**Your Q&A trail:**")
            for q, a in st.session_state.asked:
                icon = "✅" if a else "❌"
                st.markdown(f"{icon} *{q.capitalize()}* → **{'YES' if a else 'NO'}**")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄  Play Again", use_container_width=True):
            init_game()
            st.rerun()
    with col2:
        if st.button("🏠  Main Menu", use_container_width=True):
            st.session_state.started = False
            st.rerun()
    st.stop()

# ─── Q&A HISTORY ────────────────────────────
if st.session_state.asked:
    st.markdown('<div class="section-header">Your questions so far</div>', unsafe_allow_html=True)
    for q, a in st.session_state.asked:
        css = "qa-yes" if a else "qa-no"
        ans_text = "YES ✓" if a else "NO ✗"
        st.markdown(f"""
        <div class="qa-entry {css}">
            <span class="qa-q">{q.capitalize()}</span>&nbsp;&nbsp;→&nbsp;&nbsp;<span class="qa-a">{ans_text}</span>
        </div>
        """, unsafe_allow_html=True)

# ─── HINTS ──────────────────────────────────
if st.session_state.hint_used < 3 and not st.session_state.game_over:
    st.markdown('<div class="section-header">Need a hint?</div>', unsafe_allow_html=True)
    if st.button(f"💡 Reveal Hint ({3 - st.session_state.hint_used} remaining)", use_container_width=False):
        idx = st.session_state.hint_used
        if idx < len(fault["hints"]):
            st.session_state.hint_used += 1
            st.rerun()

for i in range(st.session_state.hint_used):
    if i < len(fault["hints"]):
        st.markdown(f'<div class="hint-box">💡 Hint {i+1}: {fault["hints"][i]}</div>', unsafe_allow_html=True)

# ─── ASK A QUESTION ─────────────────────────
if questions_left > 0 and not st.session_state.game_over:
    st.markdown('<div class="section-header">Ask a diagnostic question</div>', unsafe_allow_html=True)

    available_qs = [q for q in st.session_state.remaining_questions
                    if q not in [a[0] for a in st.session_state.asked]]

    if available_qs:
        selected_q = st.selectbox(
            "Select a yes/no question:",
            options=available_qs,
            format_func=lambda q: q.capitalize() + "?",
            label_visibility="collapsed"
        )

        col_ask, col_guess = st.columns([1, 1])
        with col_ask:
            if st.button("❓  Ask this question", use_container_width=True):
                answer = fault["questions"].get(selected_q, False)
                st.session_state.asked.append((selected_q, answer))
                if selected_q in st.session_state.remaining_questions:
                    st.session_state.remaining_questions.remove(selected_q)
                if len(st.session_state.asked) >= MAX_QUESTIONS:
                    st.session_state.game_over = True
                    st.session_state.won = False
                st.rerun()
        with col_guess:
            if st.button("🎯  Make my guess!", use_container_width=True):
                st.session_state.show_guess_input = True
                st.rerun()
    else:
        st.info("You've exhausted all questions. Make your guess!")
        if st.button("🎯  Make my guess!", use_container_width=True):
            st.session_state.show_guess_input = True
            st.rerun()

elif questions_left == 0 and not st.session_state.game_over:
    st.error("❌ No questions remaining! Make your guess now.")
    if st.button("🎯  Make my guess!", use_container_width=True):
        st.session_state.show_guess_input = True
        st.rerun()

# ─── GUESS INPUT ─────────────────────────────
if st.session_state.show_guess_input and not st.session_state.game_over:
    st.markdown("---")
    st.markdown('<div class="section-header">Make your diagnosis</div>', unsafe_allow_html=True)

    all_fault_names = [f["name"] for f in FAULTS]
    chosen = st.selectbox(
        "Select the fault you believe is occurring:",
        options=all_fault_names,
        label_visibility="collapsed"
    )

    col_confirm, col_cancel = st.columns([1, 1])
    with col_confirm:
        if st.button("✅  Confirm Diagnosis", use_container_width=True):
            st.session_state.won = (chosen == fault["name"])
            st.session_state.game_over = True
            st.rerun()
    with col_cancel:
        if st.button("↩️  Cancel", use_container_width=True):
            st.session_state.show_guess_input = False
            st.rerun()

# ─── SIDEBAR ─────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Plant Fault Detective")
    st.markdown("---")
    st.markdown("**Possible Faults:**")
    for f in FAULTS:
        cat = f["category"].upper()
        st.markdown(f"- {f['emoji']} {f['name']} `{cat}`")
    st.markdown("---")
    st.markdown("**Rank Guide:**")
    st.markdown("🥇 **S** — 1–3 questions")
    st.markdown("🟢 **A** — 4–5 questions")
    st.markdown("🔵 **B** — 6–7 questions")
    st.markdown("🟣 **C** — 8–9 questions")
    st.markdown("🔴 **D** — Wrong / 10 used")
    st.markdown("---")
    if st.button("🔄 New Game", use_container_width=True):
        init_game()
        st.rerun()
    if st.button("🏠 Main Menu", use_container_width=True):
        st.session_state.started = False
        st.rerun()
