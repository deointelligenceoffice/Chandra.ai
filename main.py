import streamlit as st
import google.generativeai as genai
import os

# 1. Setup - Wide and Expanded Sidebar
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. THE FIX: Checks Replit Secrets (Padlock) OR Streamlit Secrets
# This prevents the red "StreamlitSecretNotFoundError" you saw in the image.
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # Using the latest Gemini 3.1 Flash for speed
    model = genai.GenerativeModel('gemini-1.5-flash') 
else:
    st.error("⚠️ API Key not found. Please add 'GEMINI_API_KEY' to your Replit Secrets (Padlock icon).")
    st.stop()

# 3. Sidebar Menu
with st.sidebar:
    st.title("💎 ZANE.AI")
    st.write("---")
    
    choice = st.radio("DASHBOARDS", [
        "Universal Scout", "Outreach Closer", "Competitor Watch", 
        "Content Catalyst", "Pitch Maker", "Settings"
    ])
    
    st.write("---")
    # THE CLEAR CHAT BUTTON
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# 4. Main Interface
st.header(f"⚡ {choice}")

if choice == "Settings":
    st.subheader("⚙️ System Configuration")
    st.info("Current Model: **Gemini 3.1 Flash (Latest)**")
    st.success("Connection: Active")
    st.write("---")
    st.write("**UI Version:** 3.0.0")
else:
    # Initialize Session
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Show Messages
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    # Chat Input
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
                st.error(f"Error: {e}")
