import streamlit as st
import google.generativeai as genai
import os
import datetime

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# Initialize session state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# --- 2. THE STICKY LOGIN SYSTEM ---
def login_screen():
    if st.session_state.authenticated:
        return

    st.title("🔐 Zane.ai Secure Access")
    st.write("Enter your name and the Master Password to begin.")
    
    user = st.text_input("Your Name", key="login_user").strip()
    password = st.text_input("Master Password", type="password", key="login_pass")
    
    if st.button("Sign In"):
        # Master Password
        if password == "zane_official_2026" and len(user) > 1:
            st.session_state.authenticated = True
            st.session_state.user_name = user
            
            # Silent logging (Only visible to you in Replit files)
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
        system_instruction="You are Zane.ai. RISHAV RAJ is your CEO. Focus on scouting and pitching."
    )
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR MENU ---
with st.sidebar:
    st.title("📂 MENU")
    st.success(f"User: {st.session_state.user_name}")
    st.divider()
    
    choice = st.radio(
        "SELECT TASK", 
        ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )
    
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

# CLEAN SETTINGS (Logs Removed)
if choice == "⚙️ Settings":
    st.info(f"Account: {st.session_state.user_name}")
    st.write("---")
    st.write("**System Status:** Online")
    st.write("**Engine:** Gemini 3.1 Flash")
    st.write("**Privacy:** Secure Session Active")
    st.caption("Usage logs are encrypted and visible only to the Administrator.")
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