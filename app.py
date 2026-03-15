import streamlit as st
import os
from google import genai
from google.genai import types

# --- 1. CONFIGURATION & VIBE ---
st.set_page_config(page_title="Zane.ai | Elite Scout", page_icon="⚡", layout="centered")

st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stChatMessage { border-radius: 15px; margin-bottom: 10px; border: 1px solid #1E2633; }
    .stButton>button { width: 100%; border-radius: 20px; background-color: #007BFF; color: white; border: none; padding: 0.5rem; }
    .stButton>button:hover { background-color: #0056b3 !important; }

    /* Trigger Scout card */
    .trigger-card {
        background: #12151f;
        border: 1px solid #1E2633;
        border-left: 3px solid #007BFF;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
    }
    .trigger-label {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #007BFF;
        margin-bottom: 0.8rem;
    }
    .mode-badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
        padding: 0.2rem 0.7rem;
        border-radius: 999px;
        margin-left: 0.5rem;
        vertical-align: middle;
    }
    .badge-universal { background: rgba(0,123,255,0.15); color: #007BFF; border: 1px solid #007BFF55; }
    .badge-trigger   { background: rgba(0,200,120,0.15); color: #00C878; border: 1px solid #00C87855; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. THE BRAIN SETUP ---
api_key = os.environ.get('GEMINI_API_KEY')
if not api_key:
    st.error("Missing API Key! Please add 'GEMINI_API_KEY' to your Replit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

UNIVERSAL_PROMPT = (
    "You are Zane.ai, an elite AI scout and strategic consultant. "
    "Your tone is low-key, professional, and sleek (chill but high-value). "
    "You help the user find business leads, analyze social media posts, "
    "and solve complex problems across any field. "
    "Keep responses concise and avoid sounding like a generic bot."
)

TRIGGER_SCOUT_PROMPT = (
    "You are Zane.ai's Trigger Scout engine — an elite sales intelligence tool. "
    "When given an industry or company name, identify 3 to 5 realistic, specific sales triggers "
    "and craft a personalized outreach hook for each one. "
    "Sales triggers include signals like: new job postings (hiring = growth), recent funding, "
    "product launches, leadership changes, market expansion, new partnerships, or recent news. "
    "For each trigger, use this exact format:\n\n"
    "🎯 **Trigger:** [Name of the trigger]\n"
    "📰 **Signal:** [What to look for and why it matters as a buying signal]\n"
    "💬 **Hook:** [A 1–2 sentence personalized cold outreach opener referencing this trigger]\n\n"
    "---\n\n"
    "Keep it sharp, specific, and actionable. No fluff. Sound like a seasoned sales strategist."
)

# --- 3. SESSION STATE ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "scout_results" not in st.session_state:
    st.session_state.scout_results = []
if "app_mode" not in st.session_state:
    st.session_state.app_mode = "Universal Mode"

# --- 4. SIDEBAR ---
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 0.5rem 0 1.2rem 0;'>
        <span style='font-size:1.4rem; font-weight:800; background:linear-gradient(90deg,#007BFF,#00CFFF);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;'>
        ⚡ Zane Control Panel</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='font-size:0.72rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;color:#555;margin-bottom:0.5rem;'>Mode</div>", unsafe_allow_html=True)

    mode = st.radio(
        label="Mode",
        options=["Universal Mode", "Trigger Scout"],
        index=0 if st.session_state.app_mode == "Universal Mode" else 1,
        label_visibility="collapsed",
    )
    st.session_state.app_mode = mode

    st.markdown("<hr style='border-color:#1E2633; margin: 1rem 0;'>", unsafe_allow_html=True)

    if mode == "Universal Mode":
        if st.button("Clear Conversation"):
            st.session_state.chat_history = []
            st.rerun()
        st.info("Universal Mode: Ask Zane anything — leads, code, writing, strategy.")
    else:
        if st.button("Clear Scout Results"):
            st.session_state.scout_results = []
            st.rerun()
        st.info("Trigger Scout: Enter an industry or company. Zane finds sales triggers and crafts personalized hooks.")

    st.markdown("<div style='margin-top:2rem; text-align:center; font-size:0.72rem; color:#333;'>Powered by Gemini 2.5 Flash</div>", unsafe_allow_html=True)

# --- 5. MAIN UI ---

if mode == "Universal Mode":
    st.title("⚡ Zane.ai")
    st.caption("Advanced Multi-Field Scout | Universal Mode")

    for message in st.session_state.chat_history:
        role = "assistant" if message["role"] == "model" else "user"
        with st.chat_message(role):
            st.markdown(message["content"])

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
                        config=types.GenerateContentConfig(system_instruction=UNIVERSAL_PROMPT)
                    )
                    reply = response.text
                    st.markdown(reply)
                    st.session_state.chat_history.append({"role": "model", "content": reply})
                except Exception as e:
                    st.error(f"An error occurred: {e}")

else:
    # --- TRIGGER SCOUT MODE ---
    st.markdown("""
        <h2 style='margin-bottom:0;'>⚡ Zane.ai
            <span class='mode-badge badge-trigger'>Trigger Scout</span>
        </h2>
    """, unsafe_allow_html=True)
    st.caption("Enter an industry or company — Zane finds sales triggers and writes your hooks.")

    st.markdown("<div style='margin-top:1rem;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([4, 1])
    with col1:
        target = st.text_input(
            label="Target",
            placeholder="e.g. SaaS companies, fintech startups, Tesla, healthcare industry...",
            label_visibility="collapsed",
        )
    with col2:
        scout_clicked = st.button("🔍 Scout", use_container_width=True)

    if scout_clicked:
        if not target.strip():
            st.warning("Enter an industry or company name to scout.")
        else:
            with st.spinner(f"Scouting triggers for '{target}'..."):
                try:
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[types.Content(
                            role="user",
                            parts=[types.Part(text=f"Find sales triggers for: {target.strip()}")]
                        )],
                        config=types.GenerateContentConfig(system_instruction=TRIGGER_SCOUT_PROMPT)
                    )
                    result = response.text.strip()
                    st.session_state.scout_results.insert(0, {"target": target.strip(), "result": result})
                except Exception as e:
                    st.error(f"Scout failed: {e}")

    if st.session_state.scout_results:
        for item in st.session_state.scout_results:
            st.markdown(f"<div class='trigger-label'>🎯 Scout results for: {item['target']}</div>", unsafe_allow_html=True)
            st.markdown(
                f"<div class='trigger-card'>{item['result']}</div>",
                unsafe_allow_html=True
            )
            st.download_button(
                label="Download hooks",
                data=f"Target: {item['target']}\n\n{item['result']}",
                file_name=f"triggers_{item['target'].replace(' ', '_')}.txt",
                mime="text/plain",
                key=f"dl_{item['target']}",
            )
            st.markdown("<hr style='border-color:#1E2633;'>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='text-align:center; color:#333; padding: 3rem 1rem;'>
            <div style='font-size:2rem; margin-bottom:0.5rem;'>🔍</div>
            <div>Enter a target above and hit Scout to get started.</div>
        </div>
        """, unsafe_allow_html=True)
