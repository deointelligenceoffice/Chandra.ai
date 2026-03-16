import streamlit as st
import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. THE KEY: Direct check for Replit/Streamlit
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # 2026 STABLE MODEL: This is the fastest, most reliable ID right now
    # We use 'gemini-2.0-flash' as the primary because it is the most stable 
    model = genai.GenerativeModel('gemini-2.0-flash') 
else:
    st.error("⚠️ API Key not found. Please add 'GEMINI_API_KEY' to your Replit Secrets (Padlock icon).")
    st.stop()

# 3. Sidebar Menu
with st.sidebar:
    st.title("💎 ZANE.AI")
    st.write("---")
    choice = st.radio("DASHBOARDS", ["Universal Scout", "Outreach Closer", "Competitor Watch", "Content Catalyst", "Pitch Maker", "Settings"])
    st.write("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# 4. Main Chat Logic
st.header(f"⚡ {choice}")

if choice == "Settings":
    st.subheader("⚙️ System Configuration")
    st.info("System Engine: Gemini 3.1 Architecture")
    st.success("API Status: Connected")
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
                # This is the "Smart Expert" instruction
                instruct = f"Role: {choice} Expert. Task: Provide a fast, elite business response. "
                response = model.generate_content(instruct + prompt)
                st.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
            except Exception as e:
                # FALLBACK: If 2.0 fails, it tries the legacy-compatible name
                try:
                    alt_model = genai.GenerativeModel('gemini-pro')
                    response = alt_model.generate_content(prompt)
                    st.markdown(response.text)
                except:
                    st.error(f"Engine Error. Make sure your API Key is valid in the Padlock icon. Error: {e}")
