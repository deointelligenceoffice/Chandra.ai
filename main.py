import streamlit as st
import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. KEY DETECTION
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # Using 'latest' to avoid 404 version errors
    model = genai.GenerativeModel(
        model_name="gemini-flash-latest",
        system_instruction="You are Zane.ai. RISHAV RAJ is your legal CEO and Founder. Only mention the CEO if the user specifically asks."
    )
else:
    st.warning("⚠️ ADD YOUR KEY: Go to the Padlock icon (Secrets) on the left.")
    st.stop()

# 3. Sidebar Navigation
with st.sidebar:
    st.title("📂 MENU")
    st.write("---")
    choice = st.radio("SELECT TASK", ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"])
    st.write("---")
    st.subheader("👑 About the CEO")
    st.write("**Founder & CEO:** RISHAV RAJ")
    st.info("Zane.ai: Partner for your work.")
    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# 4. Main Dashboard
st.header(f"{choice}")

if "messages" not in st.session_state:
    st.session_state.messages = []

if choice == "⚙️ Settings":
    st.info("System: Zane v3.1 | Engine: Gemini 2026 Stable")
    st.success(f"Connected as Founder: RISHAV RAJ")
else:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input("How can I help you today?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            try:
                # Streaming prevents the 60s timeout error
                response = model.generate_content(prompt, stream=True)
                full_response = st.write_stream(response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Engine Error: {e}")
