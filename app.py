"""
app.py
------
Streamlit demo UI for the Party Planner multi-agent system.

Deploy target: Streamlit Community Cloud or Hugging Face Spaces.
No data is persisted anywhere - guest info lives only in st.session_state
for the current session and is discarded on refresh/close (see security.py).
"""

import streamlit as st

from agents.orchestrator import run_pipeline

st.set_page_config(page_title="Party Planner Agent", page_icon="🎉", layout="centered")

# ---------------------------------------------------------------------------
# Custom styling
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* Page background: soft warm gradient */
    .stApp {
        background: linear-gradient(160deg, #FFF9F5 0%, #FFE8DC 45%, #FFD6C9 100%);
    }

    /* Main title */
    h1 {
        font-weight: 800 !important;
        background: linear-gradient(90deg, #FF6B6B, #FF9F45);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding-bottom: 4px;
    }

    /* Section subheaders */
    h3 {
        color: #C9483E !important;
        font-weight: 700 !important;
        margin-top: 1.2rem !important;
    }

    /* Card-style container around the whole form */
    div[data-testid="stVerticalBlock"] > div:has(> div.stTextInput),
    div[data-testid="stVerticalBlock"] > div:has(> div.stNumberInput) {
        border-radius: 16px;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 12px;
        border: none;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        box-shadow: 0 2px 8px rgba(255, 107, 107, 0.25);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(255, 107, 107, 0.35);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #FF6B6B, #FF9F45);
        color: white;
    }

    /* Text inputs & number inputs: rounded, soft border */
    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        border-radius: 10px !important;
        border: 1px solid #FFD0C0 !important;
    }

    /* Tabs styling */
    button[data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        font-weight: 600;
    }

    /* Result cards */
    .result-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        border: 1px solid #FFE3D6;
    }

    /* Caption / footer text */
    .stCaption, [data-testid="stCaptionContainer"] {
        color: #8A6A63 !important;
    }

    /* Divider color */
    hr {
        border-top: 2px solid #FFD6C9 !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("<h1>🎉 Party Planner Agent</h1>", unsafe_allow_html=True)
st.caption(
    "A small multi-agent system: an Invite Agent, a Menu Agent, and a "
    "Shopping Agent (which calls a live MCP pricing server) plan your party."
)

if "guests" not in st.session_state:
    st.session_state.guests = [{"name": "", "dietary_notes": ""}]

st.markdown("### 📅 Event details")
col1, col2 = st.columns(2)
with col1:
    event_name = st.text_input("Event name", "Sam's Birthday Party")
with col2:
    event_date = st.text_input("Event date", "2026-08-15")

budget = st.number_input("💰 Total budget ($)", min_value=1.0, value=200.0, step=10.0)
event_notes = st.text_area("📝 Extra notes (venue, theme, etc.)", "Backyard, casual")

st.markdown("### 🧑‍🤝‍🧑 Guest list")
st.caption("Add each guest's name and any dietary restrictions (leave blank if none).")

for i, guest in enumerate(st.session_state.guests):
    gcol1, gcol2 = st.columns([1, 1])
    with gcol1:
        st.session_state.guests[i]["name"] = st.text_input(
            f"Guest {i + 1} name", guest["name"], key=f"name_{i}"
        )
    with gcol2:
        st.session_state.guests[i]["dietary_notes"] = st.text_input(
            f"Guest {i + 1} dietary notes", guest["dietary_notes"], key=f"diet_{i}"
        )

button_col1, button_col2 = st.columns([1, 1])
with button_col1:
    if st.button("➕ Add guest"):
        st.session_state.guests.append({"name": "", "dietary_notes": ""})
        st.rerun()
with button_col2:
    if st.button("🗑️ Remove last guest") and len(st.session_state.guests) > 1:
        st.session_state.guests.pop()
        st.rerun()

st.divider()

if st.button("🚀 Plan my party", type="primary"):
    guests = [g for g in st.session_state.guests if g["name"].strip()]

    with st.spinner("✨ Agents are working: invites → menu → shopping list..."):
        try:
            result = run_pipeline(
                raw_guests=guests,
                event_name=event_name,
                event_date=event_date,
                budget=budget,
                event_notes=event_notes,
            )
        except ValueError as e:
            st.error(f"Please fix your input: {e}")
            st.stop()
        except RuntimeError as e:
            st.error(f"Something went wrong talking to the agents: {e}")
            st.stop()

    st.success(f"🎊 Planned for {result['guest_count']} guests, budget ${result['budget']:.2f}")

    tab1, tab2, tab3 = st.tabs(["💌 Invites", "🍽️ Menu", "🛒 Shopping List"])
    with tab1:
        st.markdown(f'<div class="result-card">{st.session_state.get("_noop","")}</div>', unsafe_allow_html=True)
        st.markdown(result["invite"])
    with tab2:
        st.markdown(result["menu"])
    with tab3:
        st.markdown(result["shopping"])

st.divider()
st.caption(
    "🔒 Privacy note: guest names and dietary notes are used only in-memory "
    "for this session to generate your plan, and are never saved to disk."
)