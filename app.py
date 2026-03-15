import os
import streamlit as st
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

st.set_page_config(
    page_title="Zane.ai — Your AI Assistant",
    page_icon="⚡",
    layout="centered",
)

st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #0D0D14 !important;
        border-right: 1px solid #1e2a3a !important;
    }
    [data-testid="stSidebar"] * {
        color: #E8E8F0 !important;
    }

    /* Main background */
    .stApp {
        background-color: #0A0A0F;
    }

    /* Header */
    .zane-header {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
        border-bottom: 1px solid #1e2a3a;
        margin-bottom: 1rem;
    }
    .zane-title {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        background: linear-gradient(90deg, #007BFF, #00CFFF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.1;
        display: inline-block;
    }
    .zane-mode-badge {
        display: inline-block;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
        color: #007BFF;
        background: rgba(0,123,255,0.1);
        border: 1px solid rgba(0,123,255,0.3);
        border-radius: 999px;
        padding: 0.2rem 0.75rem;
        margin-left: 0.6rem;
        vertical-align: middle;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 0.3rem 0 !important;
    }

    /* User bubble */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown {
        background: rgba(0,123,255,0.12) !important;
        border: 1px solid rgba(0,123,255,0.25) !important;
        border-radius: 12px 12px 2px 12px !important;
        padding: 0.75rem 1rem !important;
        color: #E8E8F0 !important;
    }

    /* Zane bubble */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
        background: #12121A !important;
        border: 1px solid #1e2a3a !important;
        border-radius: 12px 12px 12px 2px !important;
        padding: 0.75rem 1rem !important;
        color: #E8E8F0 !important;
    }

    /* Chat input */
    [data-testid="stChatInput"] {
        background-color: #12121A !important;
        border: 1.5px solid #1e2a3a !important;
        border-radius: 12px !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: #007BFF !important;
        box-shadow: 0 0 0 2px rgba(0,123,255,0.15) !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #E8E8F0 !important;
        background: transparent !important;
    }
    [data-testid="stChatInput"] button {
        background: linear-gradient(90deg, #007BFF, #00CFFF) !important;
        border-radius: 8px !important;
    }

    /* Skillset selectbox */
    div[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
        background-color: #12121A !important;
        border: 1.5px solid #1e2a3a !important;
        border-radius: 8px !important;
        color: #E8E8F0 !important;
    }
    div[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div:focus-within {
        border-color: #007BFF !important;
        box-shadow: 0 0 0 2px rgba(0,123,255,0.15) !important;
    }

    /* Sidebar mode buttons */
    .stRadio > div {
        flex-direction: column;
        gap: 0.4rem;
    }
    .stRadio label {
        background: #12121A !important;
        border: 1px solid #1e2a3a !important;
        border-radius: 8px !important;
        padding: 0.5rem 0.9rem !important;
        font-size: 0.9rem !important;
        color: #aaa !important;
        cursor: pointer;
        transition: all 0.15s;
        width: 100% !important;
    }
    .stRadio label:has(input:checked) {
        border-color: #007BFF !important;
        color: #007BFF !important;
        background: rgba(0,123,255,0.1) !important;
    }

    /* Clear button */
    div[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: transparent !important;
        color: #555 !important;
        border: 1px solid #1e2a3a !important;
        border-radius: 8px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        padding: 0.5rem !important;
        margin-top: 0.5rem;
    }
    div[data-testid="stSidebar"] .stButton > button:hover {
        border-color: #e05252 !important;
        color: #e05252 !important;
        background: rgba(224,82,82,0.07) !important;
        opacity: 1 !important;
        transform: none !important;
    }

    /* Scrollable chat area */
    .chat-empty {
        text-align: center;
        color: #333;
        font-size: 1rem;
        padding: 4rem 1rem;
    }
    .chat-empty-icon {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

SKILLSETS = {
    "🎯 Lead Scout": {
        "system": "You are Zane, a sharp outreach specialist. Write short, authentic, human responses to social media posts. Reference specifics, stay concise (2–4 sentences), end with a soft call to action. No generic openers like 'Great post!'. You remember the conversation history.",
        "badge_color": "#00C896",
    },
    "🧠 General Genius": {
        "system": "You are Zane, an elite polymath. Answer any question with high-level strategy and a chill, executive vibe. You remember the conversation history.",
        "badge_color": "#9B59F5",
    },
}

MODES = {
    "💬 General": {
        "system": "You are Zane, a sharp, knowledgeable, and friendly AI assistant. Answer clearly and helpfully. Be concise but complete. Adapt your tone to match the user's question. You remember the conversation history.",
        "placeholder": "Ask me anything...",
    },
    "📱 Social Reply": {
        "system": "You are Zane, a sharp outreach specialist. Write short, authentic, human responses to social media posts. Reference specifics, stay concise (2–4 sentences), end with a soft call to action. No generic openers like 'Great post!'. You remember the conversation history.",
        "placeholder": "Paste a social media post to craft a reply...",
    },
    "💻 Code Help": {
        "system": "You are Zane, an expert software engineer. Help with coding questions, bugs, and best practices. Format code in markdown code blocks. You remember the conversation history.",
        "placeholder": "Paste code or describe your problem...",
    },
    "✍️ Writing": {
        "system": "You are Zane, a skilled writer and editor. Help write, rewrite, improve, or refine content. Match the desired tone. You remember the conversation history.",
        "placeholder": "Paste text to improve or describe what to write...",
    },
    "💡 Brainstorm": {
        "system": "You are Zane, a creative thinking partner. Generate fresh, practical ideas. Present them as a clear scannable list with brief explanations. You remember the conversation history.",
        "placeholder": "Describe what you're working on...",
    },
    "📊 Summarize": {
        "system": "You are Zane, a sharp analyst. Produce clear, concise summaries capturing key points and important details. Use bullet points where helpful. You remember the conversation history.",
        "placeholder": "Paste any text or article to summarize...",
    },
}

# --- Sidebar ---
with st.sidebar:
    st.markdown("""
    <div style='padding: 1rem 0 1.2rem 0; text-align: center;'>
        <span style='font-size:1.6rem; font-weight:800; background: linear-gradient(90deg,#007BFF,#00CFFF);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;'>
        ⚡ Zane.ai</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='font-size:0.72rem;font-weight:600;letter-spacing:1.2px;text-transform:uppercase;color:#555;margin-bottom:0.5rem;'>Zane's Skillset</div>", unsafe_allow_html=True)

    skillset = st.selectbox(
        label="Zane's Skillset",
        options=list(SKILLSETS.keys()),
        label_visibility="collapsed",
        key="skillset_select",
    )

    st.markdown("<div style='margin-top:1.2rem;font-size:0.72rem;font-weight:600;letter-spacing:1.2px;text-transform:uppercase;color:#555;margin-bottom:0.5rem;'>Mode</div>", unsafe_allow_html=True)

    mode = st.radio(
        label="Mode",
        options=list(MODES.keys()),
        label_visibility="collapsed",
        key="mode_select",
    )

    st.markdown("<div style='margin-top:1.5rem'></div>", unsafe_allow_html=True)

    if st.button("🗑 Clear conversation", key="clear_btn"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("""
    <div style='margin-top:2rem; text-align:center; font-size:0.72rem; color:#333;'>
        Powered by Gemini 2.5 Flash
    </div>
    """, unsafe_allow_html=True)

# --- Session state ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Header ---
config = MODES[mode]
skill_config = SKILLSETS[skillset]
skillset_label = skillset.split(" ", 1)[1] if " " in skillset else skillset
badge_color = skill_config["badge_color"]
st.markdown(f"""
<div class="zane-header">
    <span class="zane-title">⚡ Zane.ai</span>
    <span style="display:inline-block;font-size:0.78rem;font-weight:600;letter-spacing:1px;
    text-transform:uppercase;color:{badge_color};background:transparent;
    border:1px solid {badge_color}55;border-radius:999px;padding:0.2rem 0.75rem;
    margin-left:0.6rem;vertical-align:middle;">{skillset_label}</span>
</div>
""", unsafe_allow_html=True)

# --- Chat history ---
if not st.session_state.messages:
    st.markdown("""
    <div class="chat-empty">
        <div class="chat-empty-icon">⚡</div>
        <div>Ask Zane anything to get started.</div>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="⚡" if msg["role"] == "assistant" else "🧑"):
            st.markdown(msg["content"])

# --- Chat input ---
user_input = st.chat_input(config["placeholder"], key="chat_input")

if user_input and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})

    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input.strip())

    with st.chat_message("assistant", avatar="⚡"):
        with st.spinner("Thinking..."):
            try:
                history_text = "\n\n".join(
                    f"{'User' if m['role'] == 'user' else 'Zane'}: {m['content']}"
                    for m in st.session_state.messages[:-1]
                )
                system_prompt = skill_config["system"]
                if history_text:
                    full_prompt = f"{system_prompt}\n\nConversation so far:\n{history_text}\n\nUser: {user_input.strip()}\nZane:"
                else:
                    full_prompt = f"{system_prompt}\n\nUser: {user_input.strip()}\nZane:"

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=full_prompt,
                )
                reply = response.text.strip()

                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

            except Exception as e:
                err = f"Something went wrong: {e}"
                st.error(err)
                st.session_state.messages.append({"role": "assistant", "content": err})
