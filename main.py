import streamlit as st
import google.generativeai as genai
import pandas as pd

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Zane.ai | Business Intelligence", layout="wide")

# Custom CSS for Glassmorphic Dark Mode
st.markdown(
    """
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stButton>button { width: 100%; border-radius: 10px; background-color: #262730; color: white; border: 1px solid #4B4B4B; }
    .stSidebar { background-color: #161B22; border-right: 1px solid #30363D; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- API SETUP ---
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    # Using the 2026 Standard Model
    model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
except Exception as e:
    st.error("API Key missing or invalid. Please check your Streamlit Secrets.")

# --- SESSION STATE (Clear Chat Logic) ---
if "messages" not in st.session_state:
    st.session_state.messages = []


def clear_chat():
    st.session_state.messages = []


# --- SIDEBAR ---
with st.sidebar:
    st.title("Zane.ai")
    try:
        st.image("logo.png", width=100)
    except:
        st.info("Logo not found. Add logo.png to repo.")

    st.markdown("---")
    selected_tab = st.radio(
        "Navigation",
        [
            "Universal Scout",
            "Outreach Closer",
            "Competitor Watch",
            "Content Catalyst",
            "Pitch Maker",
            "Settings",
        ],
    )

    st.markdown("---")
    if st.button("🗑️ Clear Chat History"):
        clear_chat()
        st.rerun()

# --- MAIN CONTENT LOGIC ---
st.header(f"🚀 {selected_tab}")

# Simple chat interface for the AI tools
if selected_tab != "Settings":
    # System prompt adjustment based on tab
    prompts = {
        "Universal Scout": "You are a market research expert. Provide deep-dive trends and data.",
        "Outreach Closer": "You are a sales master. Write high-converting sales scripts.",
        "Competitor Watch": "You are a competitive intelligence analyst. Help track and beat rivals.",
        "Content Catalyst": "You are a viral content strategist. Optimize hooks and SEO.",
        "Pitch Maker": "You are a VC expert. Help draft investor pitches and sales decks.",
    }

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    if prompt := st.chat_input(f"Ask {selected_tab}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            full_prompt = f"{prompts[selected_tab]}\n\nUser Question: {prompt}"
            response = model.generate_content(full_prompt)
            st.markdown(response.text)
            st.session_state.messages.append(
                {"role": "assistant", "content": response.text}
            )

# --- SETTINGS TAB ---
else:
    st.subheader("Engine Room")
    st.write("✅ **Model:** Gemini 3.1 Flash-Lite")
    st.write("✅ **Status:** Active")
    if st.secrets["GEMINI_API_KEY"]:
        st.success("API Key Connected")
    else:
        st.error("API Key Disconnected")
