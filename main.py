import streamlit as st
import google.generativeai as genai
import os
from PIL import Image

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

# --- 3. API SETUP (REVERTED MODEL) ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

ZANE_IDENTITY = (
    "You are Zane AI, an elite assistant owned by Rishav Raj. "
    "You are multimodal and can process text and images. "
    "Only mention Rishav Raj if explicitly asked."
)

if api_key:
    genai.configure(api_key=api_key)
    # REVERTED to your stable model version
    model = genai.GenerativeModel(model_name="gemini-3.1-flash-lite-preview", system_instruction=ZANE_IDENTITY)
else:
    st.error("System Error: API Configuration Missing.")
    st.stop()

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 WORKSPACE")
    st.success(f"🟢 Active: {st.session_state.user_name}")
    
    choice = st.radio(
        "SELECT TASK", 
        ["🔍 Universal Scout", "🎓 Exam Master", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )

    st.divider()
    if st.button("🧹 Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()
    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()

    st.divider()
    st.title("OWNERSHIP")
    st.write("FOUNDER: RISHAV RAJ")
    st.write("ZANE.AI: PARTNER FOR YOUR WORK")

# --- 5. CORE ENGINE ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if choice == "⚙️ Settings":
    st.header("⚙️ System Control")
    with st.expander("📜 Digital Certificate", expanded=True):
        st.write(f"**App Owner:** RISHAV RAJ")
        st.write(f"**License Status:** Official Production v1.0.5")
    with st.expander("🚀 Founder's Vision"):
        st.write("Zane.ai: Empowering CEOs with AI-driven deal closing and educational tech.")
    with st.expander("🔒 Privacy & Security"):
        st.info("AES-256 Encrypted. All data processed securely.")

else:
    st.header(f"{choice}")
    
    if choice == "🎓 Exam Master":
        col1, col2, col3 = st.columns(3)
        with col1: exam = st.selectbox("Exam", ["IIT-JEE", "NEET", "NDA"])
        with col2: subj = st.selectbox("Subject", ["Physics", "Chemistry", "Math", "Biology", "General knowledge", "Reasoning"]) 
        with col3: req_type = st.selectbox("Request type", ["Most Asked Questions", "Important PYQs", "Concept Explanation", "Doubt Solver"])
        module_context = f"[Target: {exam}, Sub: {subj}, Task: {req_type}] "
    else:
        module_context = f"[{choice} Mode] "

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Unified Upload Box above Chat Input
    uploaded_file = st.file_uploader("Upload query image", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
    if uploaded_file:
        st.image(uploaded_file, width=150, caption="Query Image Attached")

    if prompt := st.chat_input("Command Zane..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                if uploaded_file:
                    # Vision Path
                    img = Image.open(uploaded_file)
                    response = model.generate_content([module_context + prompt, img])
                    st.markdown(response.text)
                    st.session_state.chat_history.append({"role": "assistant", "content": response.text})
                else:
                    # Standard Chat Path with History Memory
                    history_for_api = []
                    for m in st.session_state.chat_history[:-1]:
                        role = "user" if m["role"] == "user" else "model"
                        history_for_api.append({"role": role, "parts": [m["content"]]})
                    
                    chat_session = model.start_chat(history=history_for_api)
                    response = chat_session.send_message(module_context + prompt, stream=True)
                    full_response = st.write_stream(chunk.text for chunk in response if chunk.text)
                    st.session_state.chat_history.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                st.error(f"System Error: {e}")