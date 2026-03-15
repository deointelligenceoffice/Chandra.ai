import streamlit as st
import os
import google.generativeai as genai

# --- 1. CONFIGURATION & VIBE ---
st.set_page_config(page_title="Zane.ai | Elite Scout", page_icon="⚡", layout="centered")

# Custom CSS for the "Electric Blue" Dark Mode look
st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stChatMessage { border-radius: 15px; margin-bottom: 10px; border: 1px solid #1E2633; }
    .stButton>button { width: 100%; border-radius: 20px; background-color: #007BFF; color: white; border: none; }
    </style>
    """, unsafe_allow_stdio=True)

# --- 2. THE BRAIN SETUP ---
api_key = os.environ.get('GEMINI_API_KEY')
if not api_key:
    st.error("Missing API Key! Please add 'GEMINI_API_KEY' to your Replit Secrets.")
    st.stop()

genai.configure(api_key=api_key)

# The System Instruction defines Zane's personality
SYSTEM_PROMPT = (
    "You are Zane.ai, an elite AI scout and strategic consultant. "
    "Your tone is low-key, professional, and sleek (chill but high-value). "
    "You help the user find business leads, analyze social media posts, "
    "and solve complex problems across any field. "
    "Keep responses concise and avoid sounding like a generic bot."
)

model = genai.GenerativeModel(
    model_name='gemini-1.5-flash',
    system_instruction=SYSTEM_PROMPT
)

# --- 3. PERSISTENT MEMORY (SESSION STATE) ---
if "chat_session" not in st.session_state:
    # Start a fresh chat session with the model
    st.session_state.chat_session = model.start_chat(history=[])

# --- 4. USER INTERFACE ---
st.title("⚡ Zane.ai")
st.caption("Advanced Multi-Field Scout | Powered by Gemini 1.5")

# Display chat history
for message in st.session_state.chat_session.history:
    role = "assistant" if message.role == "model" else "user"
    with st.chat_message(role):
        st.markdown(message.parts[0].text)

# Chat Input Area
if prompt := st.chat_input("Ask Zane to scout, analyze, or build..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate and display Zane's response
    with st.chat_message("assistant"):
        with st.spinner("Zane is thinking..."):
            try:
                response = st.session_state.chat_session.send_message(prompt)
                st.markdown(response.text)
            except Exception as e:
                st.error(f"An error occurred: {e}")

# Sidebar for extra tools
with st.sidebar:
    st.header("Zane Control Panel")
    if st.button("Clear Conversation"):
        st.session_state.chat_session = model.start_chat(history=[])
        st.rerun()
    st.info("Zane is currently in 'Universal Mode'. He can analyze leads, write code, or draft outreach.")
