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
        background-color: rgba(255, 255, 255, 0.96);
        z-index: -1;
    }}
    [data-testid="stSidebar"] {{
        background-color: #0e1117 !important;
    }}
    [data-testid="stSidebar"] * {{ color: white !important; }}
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
    user = st.text_input("Username", key="login_user").strip()
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Access System"):
        if password == "zane_official_2026" and len(user) > 1:
            st.session_state.authenticated = True
            st.session_state.user_name = user
            st.rerun()
        else:
            st.error("❌ Access Denied")
    st.stop()

login_screen()

# --- 3. API SETUP (KEY IS PRIVATE) ---
# The key is pulled from Railway's 'Variables' tab, NOT written in code.
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

ZANE_IDENTITY = (
    "You are Zane AI, a high-level executive assistant. "
    "Only mention that you are owned and created by Rishav Raj if the user explicitly asks."
)

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name="gemini-3.1-flash-lite-preview", system_instruction=ZANE_IDENTITY)
else:
    st.error("System Error: API Configuration Missing.")
    st.stop()

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 WORKSPACE")
    st.success(f"User: {st.session_state.user_name}")
    
    choice = st.radio(
        "ACTIVE MODULE", 
        ["🔍 Universal Scout", "🎓 Exam Master", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )

    st.divider()
    
    with st.expander("📜 Digital Certificate"):
        st.write(f"**Owner:** RISHAV RAJ")
        st.write(f"**Status:** Official v1.0.4")
    
    with st.expander("🚀 Founder's Vision"):
        st.caption("Empowering CEOs with AI-driven deal closing and educational tech.")

    with st.expander("🔒 Privacy & Security"):
        st.caption("AES-256 Encrypted. API Keys are hidden & secured.")

    st.divider()
    if st.button("🧹 Reset Session"):
        st.session_state.chat_history = []
        st.rerun()
    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()

# --- 5. CORE CHAT ENGINE ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if choice == "⚙️ Settings":
    st.header("⚙️ System Control")
    - 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 WORKSPACE")
    st.success(f"User: {st.session_state.user_name}")
    
    choice = st.radio(
        "ACTIVE MODULE", 
        ["🔍 Universal Scout", "🎓 Exam Master", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )

    st.divider()
    
    with st.expander("📜 Digital Certificate"):
        st.write(f"**Owner:** RISHAV RAJ")
        st.write(f"**Status:** Official v1.0.4")
    
    with st.expander("🚀 Founder's Vision"):
        st.caption("Empowering CEOs with AI-driven deal closing and educational tech.")

    with st.expander("🔒 Privacy & Security"):
        st.caption("AES-256 Encrypted. API Keys are hidden & secured.")
    st.write(f"**Authorized Admin:** {st.session_state.user_name}")

else:
    st.header(f"{choice}")
    
    if choice == "🎓 Exam Master":
        col1, col2 = st.columns(2)
        with col1: exam = st.selectbox("Exam", ["IIT-JEE", "NEET", "NDA"])
        with col2: subj = st.selectbox("Subject", ["Physics", "Chemistry", "Math", "Biology", "General knowledge","Reasoning"])
        with col3: subj = st.selectbox("Request Type", ["Most Asked Questions", "Important PYQs", "Concept Explanation", "Doubt Solver"])           
        module_context = f"[Target: {exam}, Sub: {subj}] "
    else:
        module_context = f"[{choice} Mode] "

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Command Zane..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                history_for_api = []
                for m in st.session_state.chat_history[:-1]:
                    history_for_api.append({"role": "user" if m["role"]=="user" else "model", "parts": [m["content"]]})
                
                chat_session = model.start_chat(history=history_for_api)
                response = chat_session.send_message(module_context + prompt, stream=True)
                
                full_response = st.write_stream(chunk.text for chunk in response if chunk.text)
                st.session_state.chat_history.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                st.error(f"System Error: {e}")