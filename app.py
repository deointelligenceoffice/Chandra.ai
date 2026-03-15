import streamlit as st
import os
from google import genai
from google.genai import types

# ── CONFIG ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Zane.ai | Pro Dashboard",
    page_icon="⚡",
    layout="centered"
)

st.markdown("""
<style>
/* ── BASE ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #09090F !important;
    color: #F0F0F8 !important;
}
.stApp { background-color: #09090F !important; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #0D0D18 !important;
    border-right: 1px solid #1C1C2E !important;
}
[data-testid="stSidebar"] * { color: #D0D0E8 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #FFFFFF !important; }

/* ── SELECTBOX (skill mode dropdown) ── */
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
    background: #13131F !important;
    border: 1px solid #252540 !important;
    border-radius: 10px !important;
    color: #F0F0F8 !important;
}

/* ── BUTTONS ── */
.stButton > button {
    width: 100%;
    background: #007BFF !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.55rem 1rem !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }

/* Clear Chat button — ghost style */
div[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: 1px solid #252540 !important;
    color: #666 !important;
    font-weight: 500 !important;
    font-size: 0.82rem !important;
    border-radius: 10px !important;
}
div[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #e05252 !important;
    color: #e05252 !important;
}

/* ── CHAT MESSAGES ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.25rem 0 !important;
}
/* User bubble — iOS blue */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown {
    background: #007BFF !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 0.7rem 1rem !important;
    color: #fff !important;
    max-width: 82% !important;
    margin-left: auto !important;
}
/* Zane bubble — frosted dark */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
    background: #13131F !important;
    border: 1px solid #1C1C2E !important;
    border-radius: 18px 18px 18px 4px !important;
    padding: 0.7rem 1rem !important;
    color: #F0F0F8 !important;
    max-width: 82% !important;
}

/* ── CHAT INPUT BAR ── */
[data-testid="stChatInput"] {
    background: #13131F !important;
    border: 1.5px solid #252540 !important;
    border-radius: 16px !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #007BFF !important;
    box-shadow: 0 0 0 3px rgba(0,123,255,0.12) !important;
}
[data-testid="stChatInput"] textarea { color: #F0F0F8 !important; }
[data-testid="stChatInput"] button {
    background: #007BFF !important;
    border-radius: 10px !important;
}

/* ── HEADER ── */
.zane-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 1.2rem 0 0.5rem 0;
    border-bottom: 1px solid #1C1C2E;
    margin-bottom: 1rem;
}
.zane-logo {
    font-size: 1.6rem;
    font-weight: 900;
    background: linear-gradient(90deg, #007BFF, #00CFFF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
}
.skill-badge {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
}

/* ── COMPETITOR CARD ── */
.comp-card {
    background: #13131F;
    border: 1px solid #1C1C2E;
    border-left: 3px solid #00C896;
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    margin-bottom: 1rem;
    color: #F0F0F8;
    line-height: 1.7;
}
.comp-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: #00C896;
    margin-bottom: 0.7rem;
}

/* ── EMPTY STATE ── */
.empty-state {
    text-align: center;
    color: #2A2A3E;
    padding: 5rem 1rem;
    font-size: 0.95rem;
}
.empty-icon { font-size: 2.2rem; margin-bottom: 0.5rem; }

/* ── TEXT INPUT (competitor search) ── */
[data-testid="stTextInput"] input {
    background: #13131F !important;
    border: 1.5px solid #252540 !important;
    border-radius: 12px !important;
    color: #F0F0F8 !important;
    padding: 0.6rem 1rem !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #007BFF !important;
    box-shadow: 0 0 0 2px rgba(0,123,255,0.15) !important;
}
</style>
""", unsafe_allow_html=True)

# ── API SETUP ────────────────────────────────────────────────────────────────
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.error("Missing API Key — add GEMINI_API_KEY to Replit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# ── SKILL PROMPTS ─────────────────────────────────────────────────────────────
SKILLS = {
    "⚡ Universal Scout": {
        "system": (
            "You are Zane.ai, an elite AI scout and strategic consultant. "
            "Tone: low-key, professional, chill but high-value. "
            "Help with leads, analysis, code, writing, or any problem. "
            "Be concise. Never sound like a generic bot."
        ),
        "placeholder": "Ask Zane anything...",
        "badge": "#007BFF",
        "search": False,
    },
    "🎯 Outreach Closer": {
        "system": (
            "You are Zane.ai's Outreach Closer — a master of short, punchy, human-sounding DMs. "
            "Write cold outreach messages that feel personal, not salesy. "
            "Keep every DM under 4 sentences. Lead with a specific observation, "
            "add genuine value or curiosity, end with one soft CTA. "
            "No generic openers. No 'Hope this finds you well.' Sound like a real person."
        ),
        "placeholder": "Describe your target or paste their profile/post...",
        "badge": "#FF6B35",
        "search": False,
    },
    "🔍 Competitor Watch": {
        "system": (
            "You are Zane.ai's Competitor Watch engine. "
            "Use Google Search to find the latest trends, insights, and news (2025–2026). "
            "When asked about industry trends, always pull recent data. "
            "If asked about Jason Lemkin or Pieter Levels, search for their latest posts, "
            "tweets, essays, or interviews and summarize the key insights. "
            "Always cite your sources with dates. Be direct and data-driven."
        ),
        "placeholder": "e.g. 'Latest SaaS trends from Jason Lemkin' or 'What is Pieter Levels building in 2026?'",
        "badge": "#00C896",
        "search": True,
    },
    "📄 Pitch Creator": {
        "system": (
            "You are Zane.ai's Pitch Creator — an expert at drafting professional service proposals. "
            "Structure every pitch with: a sharp opening that names the problem, "
            "your proposed solution, key deliverables (3 max), timeline, and a confident close. "
            "Tone: executive, confident, zero fluff. Tailor every proposal to the specific client context given."
        ),
        "placeholder": "Describe the client, service, and what problem you're solving...",
        "badge": "#9B59F5",
        "search": False,
    },
}

# ── SESSION STATE ─────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "skill" not in st.session_state:
    st.session_state.skill = list(SKILLS.keys())[0]

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:1rem 0 1.4rem;'>
        <div style='font-size:1.5rem; font-weight:900;
             background:linear-gradient(90deg,#007BFF,#00CFFF);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;
             background-clip:text; letter-spacing:-0.5px;'>⚡ Zane.ai</div>
        <div style='font-size:0.7rem; color:#444; margin-top:0.2rem; letter-spacing:1px;
             text-transform:uppercase;'>Pro Dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='font-size:0.68rem;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:#444;margin-bottom:0.4rem;'>Skill Mode</div>", unsafe_allow_html=True)

    selected_skill = st.selectbox(
        label="Skill Mode",
        options=list(SKILLS.keys()),
        index=list(SKILLS.keys()).index(st.session_state.skill),
        label_visibility="collapsed",
        key="skill_select",
    )

    if selected_skill != st.session_state.skill:
        st.session_state.skill = selected_skill
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("<hr style='border-color:#1C1C2E; margin:1rem 0;'>", unsafe_allow_html=True)

    skill_cfg = SKILLS[selected_skill]
    badge_color = skill_cfg["badge"]
    skill_label = selected_skill.split(" ", 1)[1] if " " in selected_skill else selected_skill

    st.markdown(f"""
    <div style='background:{badge_color}18; border:1px solid {badge_color}44;
         border-radius:10px; padding:0.7rem 0.9rem; margin-bottom:1rem;
         font-size:0.8rem; color:{badge_color}; line-height:1.5;'>
        <strong>{selected_skill}</strong><br>
        <span style='color:#666; font-size:0.73rem;'>
        {"Drafts punchy, human DMs for cold outreach." if "Outreach" in selected_skill
         else "Live Google Search for 2026 trends & intel." if "Competitor" in selected_skill
         else "Builds pro service proposals & pitches." if "Pitch" in selected_skill
         else "Multi-field scout — ask anything."}
        </span>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑 Clear Chat", key="clear_btn"):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("<div style='margin-top:2rem;text-align:center;font-size:0.68rem;color:#2A2A3E;'>Powered by Gemini 2.5 Flash</div>", unsafe_allow_html=True)

# ── MAIN AREA ─────────────────────────────────────────────────────────────────
skill_cfg = SKILLS[selected_skill]
badge_color = skill_cfg["badge"]
skill_name = selected_skill.split(" ", 1)[1] if " " in selected_skill else selected_skill

st.markdown(f"""
<div class='zane-header'>
    <span class='zane-logo'>⚡ Zane.ai</span>
    <span class='skill-badge' style='color:{badge_color};
        background:{badge_color}18; border:1px solid {badge_color}44;'>
        {skill_name}
    </span>
    {"<span style='font-size:0.72rem;color:#00C896;margin-left:0.3rem;'>● Live Search</span>" if skill_cfg['search'] else ""}
</div>
""", unsafe_allow_html=True)

# Chat history display
if not st.session_state.chat_history:
    st.markdown(f"""
    <div class='empty-state'>
        <div class='empty-icon'>{selected_skill.split()[0]}</div>
        <div style='color:#3A3A5E; font-size:0.9rem;'>{skill_cfg['placeholder']}</div>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.chat_history:
        role = "assistant" if msg["role"] == "model" else "user"
        with st.chat_message(role, avatar="⚡" if role == "assistant" else "🧑"):
            st.markdown(msg["content"])

# Pinned chat input
if user_input := st.chat_input(skill_cfg["placeholder"], key="chat_input"):
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    st.session_state.chat_history.append({"role": "user", "content": user_input})

    with st.chat_message("assistant", avatar="⚡"):
        with st.spinner("Zane is on it..."):
            try:
                contents = [
                    types.Content(role=msg["role"], parts=[types.Part(text=msg["content"])])
                    for msg in st.session_state.chat_history
                ]

                tools = [types.Tool(google_search=types.GoogleSearch())] if skill_cfg["search"] else []

                cfg_kwargs = {"system_instruction": skill_cfg["system"]}
                if tools:
                    cfg_kwargs["tools"] = tools

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=contents,
                    config=types.GenerateContentConfig(**cfg_kwargs)
                )
                reply = response.text
                st.markdown(reply)
                st.session_state.chat_history.append({"role": "model", "content": reply})

            except Exception as e:
                st.error(f"Error: {e}")
