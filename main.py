import os
import streamlit as st
from google import genai
from google.genai import types

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Zane.ai | Pro Dashboard",
    page_icon="⚡",
    layout="wide",
)

# ── GLASSMORPHIC DARK MODE CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;900&display=swap');

*, body, html { font-family: 'Inter', sans-serif !important; }

/* Base */
.stApp, [data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse at 20% 0%, #0D1526 0%, #06060F 60%) !important;
    color: #E8E8F8 !important;
}

/* Sidebar — glass panel */
[data-testid="stSidebar"] {
    background: rgba(10, 10, 22, 0.85) !important;
    backdrop-filter: blur(24px) !important;
    -webkit-backdrop-filter: blur(24px) !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
}
[data-testid="stSidebar"] * { color: #C8C8E8 !important; }

/* Tabs */
[data-testid="stTabs"] [role="tablist"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 14px !important;
    padding: 4px !important;
    gap: 2px !important;
}
[data-testid="stTabs"] [role="tab"] {
    border-radius: 10px !important;
    color: #666 !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.45rem 0.85rem !important;
    border: none !important;
    transition: all 0.2s !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: rgba(0,123,255,0.2) !important;
    color: #5BAAFF !important;
    font-weight: 600 !important;
    box-shadow: 0 0 0 1px rgba(0,123,255,0.4) !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.2rem 0 !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown {
    background: linear-gradient(135deg, #0055CC, #007BFF) !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 0.75rem 1.1rem !important;
    color: #fff !important;
    max-width: 78% !important;
    margin-left: auto !important;
    box-shadow: 0 4px 20px rgba(0,123,255,0.25) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
    background: rgba(255,255,255,0.04) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 18px 18px 18px 4px !important;
    padding: 0.75rem 1.1rem !important;
    color: #E8E8F8 !important;
    max-width: 78% !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3) !important;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.05) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3) !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: rgba(0,123,255,0.5) !important;
    box-shadow: 0 0 0 3px rgba(0,123,255,0.1), 0 4px 24px rgba(0,0,0,0.3) !important;
}
[data-testid="stChatInput"] textarea { color: #E8E8F8 !important; }
[data-testid="stChatInput"] button {
    background: linear-gradient(135deg,#0055CC,#007BFF) !important;
    border-radius: 10px !important;
}

/* Sidebar buttons */
div[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
    color: #888 !important;
    font-size: 0.82rem !important;
    padding: 0.5rem !important;
    transition: all 0.2s !important;
}
div[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #e05252 !important;
    color: #e05252 !important;
    background: rgba(224,82,82,0.06) !important;
}

/* Settings cards */
.glass-card {
    background: rgba(255,255,255,0.03);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-right: 6px;
    vertical-align: middle;
}

/* Empty state */
.empty-state {
    text-align: center;
    padding: 5rem 2rem;
    color: rgba(255,255,255,0.12);
}
.empty-state .icon { font-size: 2.8rem; margin-bottom: 0.8rem; }
.empty-state .hint { font-size: 0.88rem; }

/* Divider */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* Hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── API SETUP ────────────────────────────────────────────────────────────────
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", None)
if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found. Add it to Replit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)
MODEL = "gemini-2.5-flash"

# ── TAB DEFINITIONS ───────────────────────────────────────────────────────────
TABS = {
    "⚡ Universal Scout": {
        "icon": "⚡",
        "placeholder": "Ask Zane anything — leads, analysis, strategy, code...",
        "system": (
            "You are Zane.ai, an elite AI scout and strategic consultant. "
            "Tone: low-key, sharp, chill but high-value. "
            "Help with leads, trends, research, code, or any complex problem. "
            "Be concise, insightful, and never sound like a generic bot."
        ),
        "search": False,
        "color": "#007BFF",
        "empty_icon": "⚡",
        "empty_hint": "Ask anything — leads, research, strategy, code.",
    },
    "🎯 Outreach Closer": {
        "icon": "🎯",
        "placeholder": "Describe your target or paste their bio/post...",
        "system": (
            "You are Zane.ai's Outreach Closer — a master of short, punchy, human-sounding DMs. "
            "Write cold messages that feel personal, not salesy. "
            "Every DM: under 4 sentences, lead with a specific observation, "
            "add genuine value, end with one soft CTA. "
            "Zero generic openers. Zero 'Hope this finds you well.' Sound like a real human."
        ),
        "search": False,
        "color": "#FF6B35",
        "empty_icon": "🎯",
        "empty_hint": "Paste a target's profile or post and Zane writes the DM.",
    },
    "🔍 Competitor Watch": {
        "icon": "🔍",
        "placeholder": "e.g. 'Latest SaaS pricing trends 2026' or 'What is Pieter Levels building?'",
        "system": (
            "You are Zane.ai's Competitor Watch engine. "
            "Use Google Search to pull the latest real-time trends, news, and intelligence (2025–2026). "
            "When researching people like Jason Lemkin or Pieter Levels, find their latest content. "
            "Always cite sources with dates. Be direct, data-driven, and strategic."
        ),
        "search": True,
        "color": "#00C896",
        "empty_icon": "🔍",
        "empty_hint": "Ask about any competitor, trend, or market — Zane searches live.",
    },
    "✨ Content Catalyst": {
        "icon": "✨",
        "placeholder": "Describe your content goal, audience, or paste a draft to improve...",
        "system": (
            "You are Zane.ai's Content Catalyst — a viral content strategist and copywriter. "
            "Create hooks, headlines, thread starters, captions, or full posts. "
            "Optimize for engagement, clarity, and shareability. "
            "Match the platform's style (LinkedIn, X/Twitter, Instagram). "
            "Lead with pattern interrupts. Keep copy punchy and human."
        ),
        "search": False,
        "color": "#9B59F5",
        "empty_icon": "✨",
        "empty_hint": "Tell Zane your platform, topic, and audience — get scroll-stopping content.",
    },
    "📄 Pitch Maker": {
        "icon": "📄",
        "placeholder": "Describe the client, your service, and the problem you're solving...",
        "system": (
            "You are Zane.ai's Pitch Maker — an expert at crafting professional service proposals. "
            "Structure every pitch: sharp problem statement, your solution, 3 key deliverables, "
            "timeline, pricing framing, and a confident close. "
            "Tone: executive, zero fluff. Tailor every proposal to the specific client."
        ),
        "search": False,
        "color": "#F5A623",
        "empty_icon": "📄",
        "empty_hint": "Describe the client and deal — Zane writes the proposal.",
    },
    "⚙️ Settings": {
        "icon": "⚙️",
        "placeholder": "",
        "system": "",
        "search": False,
        "color": "#888",
        "empty_icon": "",
        "empty_hint": "",
    },
}

TAB_NAMES = list(TABS.keys())

# ── SESSION STATE ─────────────────────────────────────────────────────────────
if "histories" not in st.session_state:
    st.session_state.histories = {t: [] for t in TAB_NAMES}
if "active_tab" not in st.session_state:
    st.session_state.active_tab = TAB_NAMES[0]

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=120)
    else:
        st.markdown("""
        <div style='text-align:center; padding:0.5rem 0 1rem;'>
            <div style='font-size:1.6rem; font-weight:900;
                 background:linear-gradient(90deg,#007BFF,#00CFFF);
                 -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                 background-clip:text; letter-spacing:-0.5px;'>⚡ Zane.ai</div>
            <div style='font-size:0.65rem; color:#333; letter-spacing:1.5px;
                 text-transform:uppercase; margin-top:2px;'>Pro Dashboard</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    st.markdown("<div style='font-size:0.65rem;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;color:#333;margin-bottom:0.6rem;'>Active Mode</div>", unsafe_allow_html=True)

    active_cfg = TABS.get(st.session_state.active_tab, TABS[TAB_NAMES[0]])
    active_color = active_cfg["color"]
    active_name = st.session_state.active_tab.split(" ", 1)[1] if " " in st.session_state.active_tab else st.session_state.active_tab

    st.markdown(f"""
    <div style='background:{active_color}15; border:1px solid {active_color}35;
         border-radius:12px; padding:0.7rem 1rem; margin-bottom:1rem;'>
        <div style='font-size:0.85rem; font-weight:600; color:{active_color};'>{active_name}</div>
        <div style='font-size:0.72rem; color:#444; margin-top:2px;'>
            {"● Live Search Active" if active_cfg.get("search") else "● Local Intelligence"}
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑 Clear Chat", key="sidebar_clear"):
        st.session_state.histories[st.session_state.active_tab] = []
        st.rerun()

    if st.button("🗑 Clear All Chats", key="sidebar_clear_all"):
        st.session_state.histories = {t: [] for t in TAB_NAMES}
        st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='text-align:center; font-size:0.65rem; color:#222;'>
        Model: gemini-2.5-flash<br>SDK: google-genai
    </div>
    """, unsafe_allow_html=True)

# ── MAIN HEADER ──────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding:0.5rem 0 1rem;'>
    <span style='font-size:1.35rem; font-weight:900;
         background:linear-gradient(90deg,#007BFF,#00CFFF);
         -webkit-background-clip:text; -webkit-text-fill-color:transparent;
         background-clip:text;'>⚡ Zane.ai</span>
    <span style='font-size:0.7rem; color:#333; margin-left:0.5rem;
         letter-spacing:1.2px; text-transform:uppercase; vertical-align:middle;'>
         Pro Dashboard
    </span>
</div>
""", unsafe_allow_html=True)

# ── 6-TAB NAVIGATION ─────────────────────────────────────────────────────────
tabs = st.tabs(TAB_NAMES)

for i, (tab_name, tab_ui) in enumerate(zip(TAB_NAMES, tabs)):
    cfg = TABS[tab_name]
    with tab_ui:
        st.session_state.active_tab = tab_name

        # ── SETTINGS TAB ──
        if tab_name == "⚙️ Settings":
            st.markdown("### Engine Room")

            api_ok = bool(api_key)
            st.markdown(f"""
            <div class='glass-card'>
                <div style='font-size:0.7rem;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:#555;margin-bottom:0.8rem;'>System Status</div>
                <div style='margin-bottom:0.5rem;'>
                    <span class='status-dot' style='background:{"#00C896" if api_ok else "#e05252"};'></span>
                    <span style='font-size:0.88rem;'>API Key — {"Connected" if api_ok else "Missing"}</span>
                </div>
                <div style='margin-bottom:0.5rem;'>
                    <span class='status-dot' style='background:#007BFF;'></span>
                    <span style='font-size:0.88rem;'>Model — gemini-2.5-flash</span>
                </div>
                <div>
                    <span class='status-dot' style='background:#9B59F5;'></span>
                    <span style='font-size:0.88rem;'>Live Search — Competitor Watch</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            modes_html = ""
            for n, cfg2 in TABS.items():
                if n == "⚙️ Settings":
                    continue
                label = n.split(" ", 1)[1] if " " in n else n
                live_tag = "<span style='font-size:0.65rem;color:#00C896;margin-left:auto;'>● Live</span>" if cfg2.get("search") else ""
                modes_html += (
                    f"<div style='display:flex;align-items:center;gap:0.6rem;margin-bottom:0.4rem;'>"
                    f"<span style='font-size:1rem;'>{cfg2['icon']}</span>"
                    f"<span style='font-size:0.85rem;color:{cfg2['color']};font-weight:500;'>{label}</span>"
                    f"{live_tag}</div>"
                )
            st.markdown(f"""
            <div class='glass-card'>
                <div style='font-size:0.7rem;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:#555;margin-bottom:0.8rem;'>Active Modes</div>
                {modes_html}
            </div>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🗑 Clear All Chats", key="settings_clear_all"):
                    st.session_state.histories = {t: [] for t in TAB_NAMES}
                    st.success("All chats cleared.")
            with col2:
                total_msgs = sum(len(v) for v in st.session_state.histories.values())
                st.markdown(f"<div style='padding:0.55rem;font-size:0.82rem;color:#555;'>{total_msgs} total messages</div>", unsafe_allow_html=True)

        # ── CHAT TABS ──
        else:
            history = st.session_state.histories[tab_name]

            if not history:
                st.markdown(f"""
                <div class='empty-state'>
                    <div class='icon'>{cfg['empty_icon']}</div>
                    <div class='hint'>{cfg['empty_hint']}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in history:
                    role = "assistant" if msg["role"] == "model" else "user"
                    with st.chat_message(role, avatar="⚡" if role == "assistant" else "🧑"):
                        st.markdown(msg["content"])

            user_input = st.chat_input(cfg["placeholder"], key=f"input_{i}")

            if user_input and user_input.strip():
                st.session_state.histories[tab_name].append({"role": "user", "content": user_input.strip()})

                with st.chat_message("user", avatar="🧑"):
                    st.markdown(user_input.strip())

                with st.chat_message("assistant", avatar="⚡"):
                    with st.spinner("Zane is thinking..."):
                        try:
                            contents = [
                                types.Content(role=m["role"], parts=[types.Part(text=m["content"])])
                                for m in st.session_state.histories[tab_name]
                            ]
                            tools = [types.Tool(google_search=types.GoogleSearch())] if cfg["search"] else []
                            cfg_kwargs = {"system_instruction": cfg["system"]}
                            if tools:
                                cfg_kwargs["tools"] = tools

                            response = client.models.generate_content(
                                model=MODEL,
                                contents=contents,
                                config=types.GenerateContentConfig(**cfg_kwargs),
                            )
                            reply = response.text
                            st.markdown(reply)
                            st.session_state.histories[tab_name].append({"role": "model", "content": reply})

                        except Exception as e:
                            st.error(f"Error: {e}")

                st.rerun()
