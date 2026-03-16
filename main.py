import streamlit as st
import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. KEY DETECTION
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # Using the stable flash model
    model = genai.GenerativeModel(
        model_name="gemini-flash-latest",
        system_instruction="You are Zane.ai. Your legal CEO and Founder is RISHAV RAJ. IMPORTANT: Only mention the CEO if the user specifically asks about the creator, founder, or CEO. Otherwise, focus entirely on the user's scouting tasks."
    )
else:
    st.warning("⚠️ ADD YOUR KEY: Go to the Padlock icon (Secrets) on the left and add 'GEMINI_API_KEY'.")
    st.stop()

# 3. Sidebar Navigation (Menu Style)
with st.sidebar:
    st.title("📂 MENU")
    st.write("---")
    
    # Updated navigation with icons
    choice = st.radio(
        "SELECT TASK", 
        ["🔍 Universal Scout", "✉️ Outreach Closer", "📊 Competitor Watch", "🚀 Content Catalyst", "🎤 Pitch Maker", "⚙️ Settings"]
    )
    
    st.write("---")
    
    # CEO & About Section inside the Sidebar
    st.subheader("👑 About the CEO")
    st.write("**Founder & CEO:** RISHAV RAJ")
    st.caption("Leading the future of AI scouting.")
    st.info("Zane.ai: Partner for your work.")
    
    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
    st.write("v1.0.0")

# 4. Main Dashboard
st.header(f"{choice}")

if choice == "⚙️ Settings":
    st.info("System: Zane v3.1 | Engine: Gemini 2026 Stable")
    st.success("API Status: Connected")
    st.write(f"Logged in as Founder: **RISHAV RAJ**")
else:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input("How can I help you today?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
            with st.chat_message("assistant"):
            try:
                # 'stream=True' keeps the connection active to prevent the 60s timeout
                response = model.generate_content(prompt, stream=True)
                
                # This displays the text live as it is generated
                full_response = st.write_stream(response)
                
                # Saves the final result to the chat history
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Engine Error: {e}")
