import streamlit as st
import google.generativeai as genai
import os
import datetime

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide")

# --- 2. MASTER LOGIN SYSTEM ---
def login():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        st.title("🔐 Zane.ai Access")
        st.write("Enter your preferred name and the Master Password.")
        
        # User chooses their own name
        user = st.text_input("Your Name / Username").strip()
        # You give them this password
        password = st.text_input("Master Password", type="password")
        
        if st.button("Login"):
            # CHANGE THIS to whatever password you want to give them
            MASTER_PASSWORD = "zane_official_2026"
            
            if password == MASTER_PASSWORD and len(user) > 1:
                st.session_state.authenticated = True
                st.session_state.user_name = user
                
                # Log the entry so you know who chose what name
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open("usage_log.txt", "a") as f:
                    f.write(f"LOGIN: {user} | TIME: {now}\n")
                
                st.rerun()
            elif len(user) <= 1:
                st.warning("Please enter a valid name.")
            else:
                st.error("❌ Incorrect Master Password")
        st.stop()

login()

# --- 3. API & MODEL SETUP ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
        system_instruction="You are Zane.ai. RISHAV RAJ is your legal CEO and Founder. Only mention the CEO if the user specifically asks."
    )
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR & MENU ---
with st.sidebar:
    st.title("📂 MENU")
    choice = st.radio("SELECT TASK", ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "⚙️ Settings"])
    st.write("---")
    st.subheader("👑 Founder")
    st.write("RISHAV RAJ")
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()

# --- 5. CHAT INTERFACE ---
st.header(f"{choice}")

if "messages" not in st.session_state:
    st.session_state.messages = []

if choice == "⚙️ Settings":
    st.success(f"Logged in as: {st.session_state.user_name}")
    st.subheader("📊 Usage Logs (Admin Only)")
    try:
        with open("usage_log.txt", "r") as f:
            st.text_area("Recent Logins", f.read(), height=300)
    except:
        st.write("No logs yet.")
else:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input("Ask Zane.ai anything..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            try:
                response = model.generate_content(prompt, stream=True)
                def stream_text():
                    for chunk in response:
                        if chunk.text:
                            yield chunk.text
                full_response = st.write_stream(stream_text())
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {e}")