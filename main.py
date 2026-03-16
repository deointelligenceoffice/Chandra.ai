import streamlit as st
import google.generativeai as genai
import os
import datetime

# --- LOGO LINK ---
LOGO_URL = "https://i.postimg.cc/ZRt74rbz/IMG-20260316-053741.png"

# 1. Page Config
st.set_page_config(
    page_title="Zane.ai", 
    page_icon=LOGO_URL, 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- BACKGROUND LOGO STYLING ---
# This makes the "Z" visible in the background of the app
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
    /* This makes the background faint so you can still read text clearly */
    .stApp::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background-color: rgba(255, 255, 255, 0.9); /* Adjust for Dark/Light mode */
        z-index: -1;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# --- 2. THE STICKY LOGIN SYSTEM ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def login_screen():
    if st.session_state.authenticated:
        return

    st.title("🔐 Zane.ai Secure Access")
    # Show logo on login page too
    st.image(LOGO_URL, width=100)
    st.write("Enter your name and the Master Password.")
    
    user = st.text_input("Your Name", key="login_user").strip()
    password = st.text_input("Master Password", type="password", key="login_pass")
    
    if st.button("Sign In"):
        if password == "zane_official_2026" and len(user) > 1:
            st.session_state.authenticated = True
            st.session_state.user_name = user
            
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open("usage_log.txt", "a") as f:
                f.write(f"LOGIN: {user} | TIME: {now}\n")
            st.rerun()
        else:
            st.error("❌ Invalid Credentials")
    st.stop()

login_screen()

# --- 3. API & MODEL SETUP ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
        system_instruction="You are Zane.ai. RISHAV RAJ is your CEO."
    )
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR MENU ---
with st.sidebar:
    # ADD LOGO TO SIDEBAR
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 MENU")
    st.success(f"User: {st.session_state.user_name}")
    st.divider()
    
    choice = st.radio("SELECT TASK", ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"])
    
    st.write("---")
    st.subheader("👑 Founder")
    st.write("RISHAV RAJ")
    
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
    
    if st.button("🚪 LOGOUT & EXIT"):
        st.session_state.authenticated = False
        st.session_state.user_name = ""
        st.rerun()

# --- 5. MAIN INTERFACE ---
st.header(f"{choice}")

if "messages" not in st.session_state:
    st.session_state.messages = []

if choice == "⚙️ Settings":
    st.info(f"Account: {st.session_state.user_name}")
    st.write("**Logo Status:** Applied to Background & Sidebar")
else:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input(f"Using {choice}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            try:
                response = model.generate_content(prompt, stream=True)
                def stream_text():
                    for chunk in response:
                        if chunk.text: yield chunk.text
                full_response = st.write_stream(stream_text())
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {e}")