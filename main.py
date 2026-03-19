import streamlit as st
import google.generativeai as genai
import os
import datetime
import base64
from streamlit_mic_recorder import mic_recorder
from gtts import gTTS

# --- LOGO LINK ---
LOGO_URL = "https://i.postimg.cc/ZRt74rbz/IMG-20260316-053741.png"

# 1. Page Config
st.set_page_config(
    page_title="Zane.ai | Official", 
    page_icon=LOGO_URL, 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- AUDIO HELPER ---
def autoplay_audio(text, lang='en'):
    tts = gTTS(text=text, lang=lang)
    tts.save("response.mp3")
    with open("response.mp3", "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        md = f'<audio autoplay="true" src="data:audio/mp3;base64,{b64}">'
        st.markdown(md, unsafe_allow_html=True)

# --- PRO UI STYLING & IDENTITY FIX ---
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
    [data-testid="stSidebar"] * {{
        color: white !important;
    }}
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

# --- 3. API SETUP & IDENTITY LOCK ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

ZANE_IDENTITY = (
    "You are Zane AI, an elite independent prototype developed and legally owned by Rishav Raj. "
    "If asked about your CEO, founder, or owner, state Rishav Raj is your creator/owner. "
    "Your purpose is to be a high-level partner for work and deal-closing."
)

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
        system_instruction=ZANE_IDENTITY
    )
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 MENU")
    st.success(f"🟢 Active: {st.session_state.user_name}")
    st.caption("Version 1.0.4 (Official Release)")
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
    with st.expander("🚀 Founder's Vision"):
        st.write("Zane.ai: Empowering CEOs with AI-driven deal closing technology.")

else:
    st.header(f"{choice}")
    
    # VOICE INPUT SECTION (MAIN SCREEN)
    st.write("### 🎙️ Speak to Zane")
    col1, col2 = st.columns([1, 4])
    with col1:
        voice_data = mic_recorder(
            start_prompt="Start Speaking",
            stop_prompt="Process Voice",
            key='main_mic'
        )
    with col2:
        v_lang = st.selectbox("Speech Language", ["en", "hi", "bn"], format_func=lambda x: {"en":"English", "hi":"Hindi", "bn":"Bengali"}[x])

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    # Input Logic
    prompt = st.chat_input(f"Using {choice}...")
    
    # If voice is used (Note: Full STT requires a Laptop/API setup, this captures the buffer)
    if voice_data:
        st.warning("Audio Captured. Once on your laptop, we will link the Whisper API to translate this to text instantly.")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            try:
                response = model.generate_content(f"Mode: {choice}. Input: {prompt}", stream=True)
                def stream_text():
                    for chunk in response:
                        if chunk.text: yield chunk.text
                full_response = st.write_stream(stream_text())
                
                # SPEAK OPTION (MAIN SCREEN)
                if st.button("🔊 Read Response Aloud"):
                    autoplay_audio(full_response, v_lang)
                
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {e}")