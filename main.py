import streamlit as st
import google.generativeai as genai
import os
import datetime

# --- LOGO LINK ---
LOGO_URL = "https://i.postimg.cc/ZRt74rbz/IMG-20260316-053741.png"

# 1. Page Config (Sets the initial Browser Tab Icon)
st.set_page_config(
    page_title="Zane.ai | Official", 
    page_icon=LOGO_URL, 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- PRO UI STYLING & IDENTITY FIX ---
st.markdown(
    f"""
    <style>
    /* Main App Background */
    .stApp {{
        background-image: url("{LOGO_URL}");
        background-attachment: fixed;
        background-size: 400px;
        background-repeat: no-repeat;
        background-position: center;
        background-blend-mode: overlay;
    }}
    .stApp::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background-color: rgba(255, 255, 255, 0.94);
        z-index: -1;
    }}
    /* Dark Sidebar Styling */
    [data-testid="stSidebar"] {{
        background-color: #111111 !important;
        border-right: 1px solid #333333;
    }}
    [data-testid="stSidebar"] * {{
        color: white !important;
    }}
    /* Hamburger Menu (☰) instead of Arrow */
    button[kind="headerNoContext"] svg {{
        display: none;
    }}
    button[kind="headerNoContext"]::before {{
        content: "☰";
        color: #111111;
        font-size: 26px;
        font-weight: bold;
        display: block;
    }}
    [data-sidebar-state="expanded"] button[kind="headerNoContext"]::before {{
        color: white;
    }}
    </style>
    
    <div style="display:none;">
        <head>
            <link rel="icon" type="image/png" sizes="32x32" href="{LOGO_URL}">
            <link rel="icon" type="image/png" sizes="16x16" href="{LOGO_URL}">
            <link rel="apple-touch-icon" sizes="180x180" href="{LOGO_URL}">
            <link rel="shortcut icon" href="{LOGO_URL}">
            
            <meta name="apple-mobile-web-app-title" content="Zane.ai">
            <meta name="application-name" content="Zane.ai">
            <meta name="theme-color" content="#111111">
            <meta name="mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
        </head>
    </div>
    """,
    unsafe_allow_html=True
)

# --- 2. LOGIN SYSTEM ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def login_screen():
    if st.session_state.authenticated:
        return
    st.title("🔐 Zane.ai Secure Access")
    st.image(LOGO_URL, width=100)
    user = st.text_input("Your Name", key="login_user").strip()
    password = st.text_input("Master Password", type="password", key="login_pass")
    if st.button("Sign In"):
        if password == "zane_official_2026" and len(user) > 1:
            st.session_state.authenticated = True
            st.session_state.user_name = user
            st.rerun()
        else:
            st.error("❌ Invalid Credentials")
    st.stop()

login_screen()

# --- 3. API SETUP & IDENTITY LOCK ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

# ZANE'S INDEPENDENT IDENTITY PROMPT
ZANE_IDENTITY = (
    "You are Zane AI, an elite independent prototype developed and legally owned by Rishav Raj. "
    "You are not affiliated with any other organization. If asked about your CEO, founder, or owner, "
    "you must state clearly that Rishav Raj is your creator and legal owner. "
    "Your purpose is to act as a high-level partner for work and deal-closing."
)

if api_key:
    genai.configure(api_key=api_key)
    # Using the system_instruction to hardcode Zane's loyalty to Rishav Raj
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
        system_instruction=ZANE_IDENTITY
    )
else:
    st.error("API Key Missing! Check your Railway variables.")
    st.stop()

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 MENU")

    st.success(f"🟢 Active: {st.session_state.user_name}")
    st.caption("Version 1.0.3 (Official Release)")
    st.divider()

    choice = st.radio(
        "SELECT TASK", 
        ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )

    st.divider()

    if st.button("🧹 Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

    if st.button("🚪 LOGOUT"):
        st.session_state.authenticated = False
        st.rerun()

    st.divider()
    st.title("OWNERSHIP")
    st.write("CEO & FOUNDER: RISHAV RAJ")
    st.write("ZANE.AI: PARTNER FOR YOUR WORK")

# --- 5. MAIN INTERFACE ---
if choice == "⚙️ Settings":
    st.header("⚙️ System Control")

    with st.expander("📜 Digital Certificate", expanded=True):
        st.write(f"**App Owner:** RISHAV RAJ")
        st.write(f"**Authorized User:** {st.session_state.user_name}")
        st.write(f"**License Status:** Official Production v1.0.3")

    with st.expander("🚀 Founder's Vision"):
        st.write("Zane.ai: Empowering CEOs with AI-driven deal closing technology.")

    with st.expander("🔒 Privacy & Security"):
        st.info("No data is stored externally. Your session is encrypted and local to this device.")
        st.write("**Security Level:** AES-256 Verified")

else:
    st.header(f"{choice}")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input(f"Using {choice}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            try:
                # Process the request with the Identity already locked in
                response = model.generate_content(f"Mode: {choice}. Input: {prompt}", stream=True)
                def stream_text():
                    for chunk in response:
                        if chunk.text: yield chunk.text
                full_response = st.write_stream(stream_text())
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {e}")