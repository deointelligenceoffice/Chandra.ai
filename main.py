import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Zane.ai | Pro Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;900&display=swap');
*, body, html { font-family: 'Inter', sans-serif !important; }
.stApp, [data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse at 20% 0%, #0D1526 0%, #06060F 60%) !important;
    color: #E8E8F8 !important;
}
[data-testid="collapsedControl"] {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    position: fixed !important;
    top: 50% !important;
    left: 0 !important;
    transform: translateY(-50%) !important;
    width: 40px !important;
    height: 80px !important;
    background: linear-gradient(160deg, #007BFF 0%, #0044CC 100%) !important;
    border: none !important;
    border-radius: 0 16px 16px 0 !important;
    box-shadow: 4px 0 24px rgba(0,123,255,0.55) !important;
    cursor: pointer !important;
    z-index: 99999 !important;
    transition: width 0.2s !important;
}
[data-testid="collapsedControl"]:hover { width: 48px !important; }
[data-testid="collapsedControl"] svg { width: 18px !important; height: 18px !important; stroke: #fff !important; fill: none !important; }
[data-testid="collapsedControl"]::after {
    content: "Menu" !important;
    font-size: 0.5rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    color: rgba(255,255,255,0.85) !important;
}
@media (max-width: 768px) {
    [data-testid="collapsedControl"] { width: 48px !important; height: 88px !important; }
}
[data-testid="stSidebar"] {
    background: rgba(10,10,22,0.95) !important;
    backdrop-filter: blur(24px) !important;
    border-right: 1px solid rgba(255,255,255,0.07) !important;
}
[data-testid="stSidebar"] * { color: #B0B0D0 !important; }
div[data-testid="stSidebar"] .nav-inactive .stButton > button {
    width: 100% !important;
    background: transparent !important;
    border: none !important;
    border-radius: 10px !important;
    color: #9090B8 !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    text-align: left !important;
    padding: 0.48rem 0.85rem !important;
    margin-bottom: 2px !important;
    transition: all 0.15s !important;
}
div[data-testid="stSidebar"] .nav-inactive .stButton > button:hover {
    background: rgba(255,255,255,0.06) !important;
    color: #D0D0F0 !important;
}
div[data-testid="stSidebar"] .nav-active .stButton > button {
    width: 100% !important;
    background: rgba(0,123,255,0.15) !important;
    border: 1px solid rgba(0,123,255,0.35) !important;
    border-radius: 10px !important;
    color: #5BAAFF !important;
    font-size: 0.88rem !important;
    font-weight: 700 !important;
    text-align: left !important;
    padding: 0.48rem 0.85rem !important;
    margin-bottom: 2px !important;
}
div[data-testid="stSidebar"] .nav-clear .stButton > button {
    width: 100% !important;
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    color: #555 !important;
    font-size: 0.8rem !important;
    padding: 0.45rem !important;
    transition: all 0.2s !important;
}
div[data-testid="stSidebar"] .nav-clear .stButton > button:hover {
    border-color: #e05252 !important;
    color: #e05252 !important;
    background: rgba(224,82,82,0.06) !important;
}
[data-testid="stChatMessage"] { background: transparent !important; border: none !important; padding: 0.2rem 0 !important; }
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown {
    background: linear-gradient(135deg,#0055CC,#007BFF) !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 0.75rem 1.1rem !important;
    color: #fff !important;
    max-width: 78% !important;
    margin-left: auto !important;
    box-shadow: 0 4px 20px rgba(0,123,255,0.25) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 18px 18px 18px 4px !important;
    padding: 0.75rem 1.1rem !important;
    color: #E8E8F8 !important;
    max-width: 78% !important;
}
[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
}
[data-testid="stChatInput"]:focus-within { border-color: rgba(0,123,255,0.5) !important; }
[data-testid="stChatInput"] textarea { color: #E8E8F8 !important; }
[data-testid="stChatInput"] button { background: linear-gradient(135deg,#0055CC,#007BFF) !important; border-radius: 10px !important; }
.glass-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.status-dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px; vertical-align:middle; }
.empty-state { text-align:center; padding:5rem 2rem; color:rgba(255,255,255,0.12); }
.empty-state .icon { font-size:2.8rem; margin-bottom:0.8rem; }
.empty-state .hint { font-size:0.88rem; }
hr { border-color: rgba(255,255,255,0.06) !important; }
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY not found. Add it to Replit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)
MODEL = "gemini-2.5-flash"

TABS = {
    "⚡ Universal Scout": {
        "icon": "⚡", "color": "#007BFF", "search": False,
        "placeholder": "Ask Zane anything — leads, analysis, strategy, code...",
        "empty_icon": "⚡", "empty_hint": "Ask anything — leads, research, strategy, code.",
        "system": "You are Zane.ai, an elite AI scout and strategic consultant. Tone: sharp, concise, high-value — never sound like a generic bot. Help with leads, trends, research, code, or any complex problem.",
    },
    "🎯 Outreach Closer": {
        "icon": "🎯", "color": "#FF6B35", "search": False,
        "placeholder": "Describe your target or paste their bio/post...",
        "empty_icon": "🎯", "empty_hint": "Paste a target's profile or post — Zane writes the DM.",
        "system": "You are Zane.ai's Outreach Closer — master of short, punchy, human-sounding DMs. Write cold messages that feel personal, never salesy. Every DM: under 4 sentences, specific opener, soft CTA. Sound like a real human.",
    },
    "🔍 Competitor Watch": {
        "icon": "🔍", "color": "#00C896", "search": True,
        "placeholder": "e.g. 'Latest SaaS trends 2026' or 'What is Pieter Levels building?'",
        "empty_icon": "🔍", "empty_hint": "Ask about any competitor, trend, or market — Zane searches live.",
        "system": "You are Zane.ai's Competitor Watch engine. Use Google Search to pull real-time trends, news, and intelligence (2025-2026). Always cite sources with dates. Be direct and data-driven.",
    },
    "✨ Content Catalyst": {
        "icon": "✨", "color": "#9B59F5", "search": False,
        "placeholder": "Describe your content goal, platform, or paste a draft to improve...",
        "empty_icon": "✨", "empty_hint": "Tell Zane your platform and topic — get scroll-stopping content.",
        "system": "You are Zane.ai's Content Catalyst — viral content strategist and copywriter. Create hooks, headlines, threads, captions, or full posts. Optimize for engagement and shareability. Keep copy punchy and human.",
    },
    "📄 Pitch Maker": {
        "icon": "📄", "color": "#F5A623", "search": False,
        "placeholder": "Describe the client, your service, and the problem you're solving...",
        "empty_icon": "📄", "empty_hint": "Describe the client and deal — Zane writes the proposal.",
        "system": "You are Zane.ai's Pitch Maker — expert at professional service proposals. Structure: problem statement, solution, 3 deliverables, timeline, confident close. Tone: executive, zero fluff.",
    },
    "⚙️ Settings": {
        "icon": "⚙️", "color": "#888", "search": False,
        "placeholder": "", "empty_icon": "", "empty_hint": "", "system": "",
    },
}

TAB_NAMES = list(TABS.keys())

if "histories" not in st.session_state:
    st.session_state.histories = {t: [] for t in TAB_NAMES}
if "active_tab" not in st.session_state:
    st.session_state.active_tab = TAB_NAMES[0]

with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=120)
    else:
        st.markdown("""
        <div style='text-align:center;padding:0.5rem 0 1.2rem;'>
            <div style='font-size:1.6rem;font-weight:900;background:linear-gradient(90deg,#007BFF,#00CFFF);
                 -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;'>
                 ⚡ Zane.ai</div>
            <div style='font-size:0.62rem;color:#333;letter-spacing:1.5px;text-transform:uppercase;margin-top:2px;'>
                Pro Dashboard</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:0.62rem;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;color:#333;margin-bottom:0.4rem;'>Navigation</div>", unsafe_allow_html=True)

    for nav_name in TAB_NAMES:
        css_class = "nav-active" if nav_name == st.session_state.active_tab else "nav-inactive"
        st.markdown(f"<div class='{css_class}'>", unsafe_allow_html=True)
        if st.button(nav_name, key=f"nav_{nav_name}"):
            st.session_state.active_tab = nav_name
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div class='nav-clear'>", unsafe_allow_html=True)
    if st.button("🗑  Clear Chat", key="sidebar_clear"):
        st.session_state.histories[st.session_state.active_tab] = []
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div class='nav-clear'>", unsafe_allow_html=True)
    if st.button("🗑  Clear All Chats", key="sidebar_clear_all"):
        st.session_state.histories = {t: [] for t in TAB_NAMES}
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;font-size:0.62rem;color:#222;line-height:1.8;'>⚡ Zane.ai · Pro Dashboard<br>Powered by Gemini 2.5 Flash</div>", unsafe_allow_html=True)

tab_name = st.session_state.active_tab
cfg = TABS[tab_name]
tab_color = cfg["color"]
tab_label = tab_name.split(" ", 1)[1] if " " in tab_name else tab_name
live_badge = "<span style='font-size:0.7rem;color:#00C896;margin-left:0.5rem;vertical-align:middle;'>● Live Search</span>" if cfg.get("search") else ""

st.markdown(f"""
<div style='padding:0.4rem 0 1.2rem;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:1rem;'>
    <span style='font-size:1.3rem;font-weight:900;background:linear-gradient(90deg,#007BFF,#00CFFF);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;'>⚡ Zane.ai</span>
    <span style='font-size:0.65rem;color:#333;margin-left:0.5rem;letter-spacing:1.2px;
         text-transform:uppercase;vertical-align:middle;'>Pro Dashboard</span>
    <span style='margin-left:1rem;font-size:0.76rem;font-weight:600;color:{tab_color};
         background:{tab_color}18;border:1px solid {tab_color}35;border-radius:999px;
         padding:0.18rem 0.7rem;vertical-align:middle;'>{tab_label}</span>
    {live_badge}
</div>
""", unsafe_allow_html=True)

if tab_name == "⚙️ Settings":
    st.markdown("### Engine Room")
    dot = "#00C896" if api_key else "#e05252"
    lbl = "Connected" if api_key else "Missing"
    st.markdown(f"""
    <div class='glass-card'>
        <div style='font-size:0.68rem;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:#444;margin-bottom:0.8rem;'>System Status</div>
        <div style='margin-bottom:0.5rem;'><span class='status-dot' style='background:{dot};'></span><span style='font-size:0.88rem;'>API Key — {lbl}</span></div>
        <div style='margin-bottom:0.5rem;'><span class='status-dot' style='background:#007BFF;'></span><span style='font-size:0.88rem;'>Model — Gemini 2.5 Flash</span></div>
        <div><span class='status-dot' style='background:#9B59F5;'></span><span style='font-size:0.88rem;'>Live Search — Competitor Watch</span></div>
    </div>""", unsafe_allow_html=True)
    modes_html = ""
    for n, c2 in TABS.items():
        if n == "⚙️ Settings":
            continue
        lbl2 = n.split(" ", 1)[1] if " " in n else n
        lt = "<span style='font-size:0.65rem;color:#00C896;margin-left:auto;'>● Live</span>" if c2.get("search") else ""
        modes_html += f"<div style='display:flex;align-items:center;gap:0.6rem;margin-bottom:0.45rem;'><span style='font-size:1rem;'>{c2['icon']}</span><span style='font-size:0.85rem;color:{c2['color']};font-weight:500;'>{lbl2}</span>{lt}</div>"
    st.markdown(f"""
    <div class='glass-card'>
        <div style='font-size:0.68rem;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:#444;margin-bottom:0.8rem;'>Active Modes</div>
        {modes_html}
    </div>""", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑 Clear All Chats", key="settings_clear"):
            st.session_state.histories = {t: [] for t in TAB_NAMES}
            st.success("All chats cleared.")
    with col2:
        total = sum(len(v) for v in st.session_state.histories.values())
        st.markdown(f"<div style='padding:0.55rem;font-size:0.82rem;color:#444;'>{total} total messages</div>", unsafe_allow_html=True)

else:
    history = st.session_state.histories[tab_name]
    if not history:
        st.markdown(f"<div class='empty-state'><div class='icon'>{cfg['empty_icon']}</div><div class='hint'>{cfg['empty_hint']}</div></div>", unsafe_allow_html=True)
    else:
        for msg in history:
            role = "assistant" if msg["role"] == "model" else "user"
            with st.chat_message(role, avatar="⚡" if role == "assistant" else "🧑"):
                st.markdown(msg["content"])

    user_input = st.chat_input(cfg["placeholder"])
    if user_input and user_input.strip():
        clean = user_input.strip()
        st.session_state.histories[tab_name].append({"role": "user", "content": clean})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(clean)
        with st.chat_message("assistant", avatar="⚡"):
            with st.spinner("Zane is thinking..."):
                try:
                    contents = [types.Content(role=m["role"], parts=[types.Part(text=m["content"])]) for m in st.session_state.histories[tab_name]]
                    tools = [types.Tool(google_search=types.GoogleSearch())] if cfg["search"] else []
                    cfg_kwargs = {"system_instruction": cfg["system"]}
                    if tools:
                        cfg_kwargs["tools"] = tools
                    response = client.models.generate_content(model=MODEL, contents=contents, config=types.GenerateContentConfig(**cfg_kwargs))
                    reply = response.text
                    st.markdown(reply)
                    st.session_state.histories[tab_name].append({"role": "model", "content": reply})
                except Exception as e:
                    st.error(f"Error: {e}")
        st.rerun()
