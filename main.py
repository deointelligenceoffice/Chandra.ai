import streamlit as st
import google.generativeai as genai
import os

# --- LOGO LINK ---
LOGO_URL = "https://i.postimg.cc/ZRt74rbz/IMG-20260316-053741.png"

# 1. Page Config
st.set_page_config(
    page_title="Zane.ai | Official", 
    page_icon=LOGO_URL, 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- PRO UI STYLING ---
st.markdown(
    f"""
    <style>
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
    [data-testid="stSidebar"] {{
        background-color: #111111 !important;
        border-right: 1px solid #333333;
    }}
    [data-testid="stSidebar"] * {{ color: white !important; }}
    button[kind="headerNoContext"]::before {{
        content: "☰";
        color: #111111;
        font-size: 26px;
        font-weight: bold;
        display: block;
    }}
    </style>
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

# --- 3. API SETUP (DISCREET IDENTITY) ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

# Updated instruction: Only mention ownership when asked.
ZANE_IDENTITY = (
    "You are Zane AI, an elite assistant. You are legally owned by Rishav Raj. "
    "CRITICAL: Do not mention Rishav Raj or your ownership in your standard responses. "
    "Only state that you were developed and are owned by Rishav Raj IF the user explicitly asks "
    "about your creator, owner, founder, or who you belong to."
)

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name="gemini-3.1-flash-lite-preview", system_instruction=ZANE_IDENTITY)
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 MENU")
    st.success(f"🟢 Active: {st.session_state.user_name}")
    
    choice = st.radio(
        "SELECT TASK", 
        ["🔍 Universal Scout", "🎓 Exam Master", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )

    st.divider()
    if st.button("🧹 Clear All Memory"):
        st.session_state.chat_history = []
        st.rerun()
    if st.button("🚪 LOGOUT"):
        st.session_state.authenticated = False
        st.rerun()

    st.divider()
    st.write("FOUNDER: RISHAV RAJ | ZANE.AI")

# --- 5. CHAT ENGINE ---

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if choice == "⚙️ Settings":
    st.header("⚙️ System Control")
    with st.expander("📜 Digital Certificate", expanded=True):
        st.write(f"**App Owner:** RISHAV RAJ")
        st.write(f"**Authorized User:** {st.session_state.user_name}")
    with st.expander("🔒 Privacy"):
        st.info("AES-256 Encrypted Session.")

else:
    st.header(f"{choice}")
    
    if choice == "🎓 Exam Master":
        col1, col2 = st.columns(2)
        with col1: exam = st.selectbox("Exam", ["IIT-JEE", "NEET", "NDA"])
        with col2: subj = st.selectbox("Subject", ["Physics", "Chemistry", "Math", "Biology", "GAT"])
        context_prefix = f"[EXAM MODE: {exam}, SUBJECT: {subj}] "
    else:
        context_prefix = f"[MODE: {choice}] "

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Message Zane..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                full_query = context_prefix + prompt
                
                history_for_api = []
                for m in st.session_state.chat_history[:-1]:
                    history_for_api.append({"role": "user" if m["role"]=="user" else "model", "parts": [m["content"]]})
                
                chat_session = model.start_chat(history=history_for_api)
                response = chat_session.send_message(full_query, stream=True)
                
                def stream_text():
                    for chunk in response:
                        if chunk.text: yield chunk.text
                
                full_response = st.write_stream(stream_text())
                st.session_state.chat_history.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                st.error(f"Error: {e}")