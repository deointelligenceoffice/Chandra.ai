import streamlit as st
import google.generativeai as genai

# 1. Setup - Always Expanded for easy access
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. The Latest Brain: Gemini 3.1 Flash
api_key = st.secrets.get("GEMINI_API_KEY", "")
if api_key:
    genai.configure(api_key=api_key)
    # Using the newest 2026 model ID
    model = genai.GenerativeModel('gemini-3.1-flash-preview')

# 3. The Sidebar
with st.sidebar:
    st.title("💎 ZANE.AI")
    st.caption("Running Gemini 3.1 Series")
    st.write("---")
    
    choice = st.radio("DASHBOARDS", [
        "Universal Scout", "Outreach Closer", "Competitor Watch", 
        "Content Catalyst", "Pitch Maker", "Settings"
    ])
    
    st.write("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# 4. Main Interface
st.header(f"⚡ {choice}")

if choice == "Settings":
    st.subheader("⚙️ App Configuration")
    st.info("Current Model: **Gemini 3.1 Flash (Latest)**")
    st.success("Connection: Active" if api_key else "Connection: Waiting for API Key")
    st.write("---")
    st.write("**Performance Mode:** Optimized for Speed")
    st.write("**UI Version:** 3.0.0")
else:
    # Initialize Session
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input("Ask Zane..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            if api_key:
                try:
                    # Logic to handle different tool personalities
                    instruct = f"You are Zane.ai's {choice} expert. Be fast and concise. "
                    response = model.generate_content(instruct + prompt)
                    st.write(response.text)
                    st.session_state.messages.append({"role": "assistant", "content": response.text})
                except Exception as e:
                    st.error(f"Model Error: {e}")
            else:
                st.warning("Connect your API Key in Streamlit Secrets to start.")
