import streamlit as st
import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. KEY DETECTION
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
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
                # 1. Start the stream
                response = model.generate_content(prompt, stream=True)
                
                # 2. This helper function extracts ONLY the text from the raw data
                def stream_text():
                    for chunk in response:
                        if chunk.text:
                            yield chunk.text

                # 3. This displays the clean text word-by-word
                full_response = st.write_stream(stream_text())
                
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Engine Error: {e}") 