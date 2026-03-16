import streamlit as st
import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. THE FIX: Smart Key Detection
# This line avoids the "SecretsNotFoundError" by checking both Streamlit and Replit systems.
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # UPDATED MODEL NAME FOR 2026: Using the latest 3.1 stable version
    model = genai.GenerativeModel('gemini-3.1-flash-preview') 
else:
    st.error("⚠️ API Key not found. Please add 'GEMINI_API_KEY' to your Replit Secrets (Padlock icon).")
    st.stop()

# 3. Sidebar with All Features
with st.sidebar:
    st.title("💎 ZANE.AI")
    st.write("---")
    choice = st.radio("DASHBOARDS", [
        "Universal Scout", "Outreach Closer", "Competitor Watch", 
        "Content Catalyst", "Pitch Maker", "Settings"
    ])
    st.write("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# 4. Main Chat Logic
st.header(f"⚡ {choice}")

if choice == "Settings":
    st.subheader("⚙️ System Configuration")
    st.info("Model: Gemini 3.1 Flash (Latest)")
    st.success("Connection: Active")
else:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input(f"Ask Zane about {choice}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            try:
                # Custom instruction based on menu choice
                instruct = f"You are Zane.ai's {choice} expert. Be professional and fast. "
                response = model.generate_content(instruct + prompt)
                st.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
            except Exception as e:
                # Catching errors so the whole screen doesn't turn red
                st.error(f"Something went wrong: {e}")
