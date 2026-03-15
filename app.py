import streamlit as st
import os
from google import genai
from google.genai import types

# --- 1. CONFIGURATION & VIBE ---
st.set_page_config(page_title="Zane.ai | Elite Scout", page_icon="⚡", layout="centered")

# Custom CSS for the "Electric Blue" Dark Mode look
st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stChatMessage { border-radius: 15px; margin-bottom: 10px; border: 1px solid #1E2633; }
    .stButton>button { width: 100%; border-radius: 20px; background-color: #007BFF; color: white; border: none; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. THE BRAIN SETUP ---
api_key = os.environ.get('GEMINI_API_KEY')
if not api_key:
    st.error("Missing API Key! Please add 'GEMINI_API_KEY' to your Replit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# The System Instruction defines Zane's personality
SYSTEM_PROMPT = (
    "You are Zane.ai, an elite AI scout and strategic consultant. "
    "Your tone is low-key, professional, and sleek (chill but high-value). "
    "You help the user find business leads, analyze social media posts, "
    "and solve complex problems across any field. "
    "Keep responses concise and avoid sounding like a generic bot."
)

# --- 3. PERSISTENT MEMORY (SESSION STATE) ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- 4. USER INTERFACE ---
st.title("⚡ Zane.ai")
st.caption("Advanced Multi-Field Scout | Powered by Gemini 2.5")

# Display chat history
for message in st.session_state.chat_history:
    role = "assistant" if message["role"] == "model" else "user"
    with st.chat_message(role):
        st.markdown(message["content"])

# Chat Input Area
if prompt := st.chat_input("Ask Zane to scout, analyze, or build..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.chat_history.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Zane is thinking..."):
            try:
                contents = [
                    types.Content(
                        role=msg["role"],
                        parts=[types.Part(text=msg["content"])]
                    )
                    for msg in st.session_state.chat_history
                ]

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    )
                )
                reply = response.text
                st.markdown(reply)
                st.session_state.chat_history.append({"role": "model", "content": reply})
            except Exception as e:
                st.error(f"An error occurred: {e}")

# Sidebar for extra tools
with st.sidebar:
    st.header("Zane Control Panel")
    if st.button("Clear Conversation"):
        st.session_state.chat_history = []
        st.rerun()
    st.info("Zane is currently in 'Universal Mode'. He can analyze leads, write code, or draft outreach.")
