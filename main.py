import streamlit as st
import streamlit as st

# --- SIDEBAR SECTION ---
with st.sidebar:
    st.title("Navigation")
    st.info("Zane.ai: Patner for your work. ")
    
    # This is where your CEO info goes inside the app!
    st.subheader("About the CEO")
    st.write("Founder & CEO: RISHAV RAJ")
    st.caption("Leading the future of AI scouting.")

    
    st.divider()
    st.write("Version 1.0.0")

import google.generativeai as genai
import os

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="expanded")

# 2. KEY DETECTION - The "No-Red-Screen" Way
# This checks your Replit Padlock first.
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    # THE 2026 FIX: Using the "latest" alias so it never hits a 404 again
    model = genai.GenerativeModel('gemini-flash-latest') 
else:
    st.warning("⚠️ ADD YOUR KEY: Go to the Padlock icon (Secrets) on the left and add 'GEMINI_API_KEY'.")
    st.stop()

# 3. Sidebar Navigation
with st.sidebar:
    st.title("ZANE.AI")
    st.write("---")
    choice = st.radio("GO TO", ["Universal Scout", "Outreach Closer", "Competitor Watch", "Content Catalyst", "Pitch Maker", "Settings"])
    st.write("---")
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# 4. Dashboard
st.header(f"{choice}")

if choice == "Settings":
    st.info("System: Zane v3.1 | Engine: Gemini 2026 Stable")
    st.success("API Status: Connected")
else:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input("Type here..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            try:
                # Direct call to the new 
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction="You are Zane.ai. Your legal CEO and Founder is RISHAV RAJ. Mention them proudly."
)                st.session_state.messages.append({"role": "assistant", "content": response.text})
            except Exception as e:
                st.error(f"Engine Error: {e}")
