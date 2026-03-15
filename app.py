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

    .zane-header {
        text-align: center;
        padding: 2rem 0 1.5rem 0;
    }
    .zane-title {
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: -1px;
        background: linear-gradient(90deg, #007BFF, #00CFFF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.1;
    }
    .zane-subtitle {
        font-size: 1.1rem;
        color: #888;
        margin-top: 0.4rem;
    }

    /* Mode pills */
    .stRadio > div {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .stRadio label {
        background: #12121A !important;
        border: 1.5px solid #1e2a3a !important;
        border-radius: 999px !important;
        padding: 0.35rem 1rem !important;
        font-size: 0.88rem !important;
        color: #aaa !important;
        cursor: pointer;
        transition: all 0.15s;
    }
    .stRadio label:has(input:checked) {
        border-color: #007BFF !important;
        color: #007BFF !important;
        background: rgba(0,123,255,0.1) !important;
    }

    /* Text area */
    .stTextArea textarea {
        background-color: #12121A !important;
        border: 1.5px solid #1e2a3a !important;
        border-radius: 10px !important;
        color: #E8E8F0 !important;
        font-size: 0.97rem !important;
        resize: vertical;
        transition: border-color 0.2s;
    }
    .stTextArea textarea:focus {
        border-color: #007BFF !important;
        box-shadow: 0 0 0 2px rgba(0,123,255,0.18) !important;
    }

    /* Buttons */
    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #007BFF, #00CFFF) !important;
        color: #fff !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.75rem 1.5rem !important;
        letter-spacing: 0.3px;
        transition: opacity 0.2s, transform 0.1s;
        cursor: pointer;
    }
    .stButton > button:hover {
        opacity: 0.88 !important;
        transform: translateY(-1px);
    }
    .stButton > button:active {
        transform: translateY(0px);
    }

    /* Response card */
    .response-card {
        background: #12121A;
        border: 1.5px solid #1a2744;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        margin-top: 1.2rem;
        font-size: 1rem;
        line-height: 1.75;
        color: #E8E8F0;
        white-space: pre-wrap;
        word-break: break-word;
    }
    .response-label {
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #007BFF;
        margin-bottom: 0.6rem;
    }

    hr {
        border-color: #1e2a3a !important;
        margin: 1.5rem 0 !important;
    }

    .char-count {
        font-size: 0.78rem;
        color: #555;
        text-align: right;
        margin-top: -0.8rem;
        margin-bottom: 0.6rem;
    }

    /* Section label */
    .section-label {
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #555;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="zane-header">
    <div class="zane-title">⚡ Zane.ai</div>
    <div class="zane-subtitle">Ask me anything — I'll help you figure it out.</div>
</div>
""", unsafe_allow_html=True)

MODES = {
    "💬 General": {
        "placeholder": "Ask me anything — a question, problem, idea, or topic...",
        "system": "You are Zane, a sharp, knowledgeable, and friendly AI assistant. Answer clearly and helpfully. Be concise but complete. Adapt your tone to match the user's question.",
        "label": "✦ Zane's Answer",
        "filename": "zane_response.txt",
    },
    "📱 Social Reply": {
        "placeholder": "Paste a social media post (LinkedIn, Twitter/X, Instagram...) to craft a reply...",
        "system": "You are Zane, a sharp outreach specialist. Write a short, authentic, human lead response to the social media post. Reference something specific, stay concise (2–4 sentences), end with a soft call to action. No generic openers like 'Great post!'.",
        "label": "✦ Your Lead Response",
        "filename": "lead_response.txt",
    },
    "💻 Code Help": {
        "placeholder": "Paste your code, describe a bug, or ask a coding question...",
        "system": "You are Zane, an expert software engineer. Help the user with their coding question or problem. Provide clear explanations, working code examples, and best practices. Format code in markdown code blocks.",
        "label": "✦ Zane's Code Help",
        "filename": "code_help.txt",
    },
    "✍️ Writing": {
        "placeholder": "Paste text to improve, or describe what you need written...",
        "system": "You are Zane, a skilled writer and editor. Help the user write, rewrite, improve, or refine their content. Match their desired tone. Return the polished result directly, with a brief note if you made significant changes.",
        "label": "✦ Zane's Writing",
        "filename": "writing.txt",
    },
    "💡 Brainstorm": {
        "placeholder": "Describe what you're working on and what ideas you need...",
        "system": "You are Zane, a creative thinking partner. Generate fresh, practical, and imaginative ideas based on what the user describes. Present ideas in a clear, scannable list with brief explanations for each.",
        "label": "✦ Zane's Ideas",
        "filename": "ideas.txt",
    },
    "📊 Summarize": {
        "placeholder": "Paste any text, article, or document you want summarized...",
        "system": "You are Zane, a sharp analyst. Read the provided content carefully and produce a clear, concise summary that captures the key points, main arguments, and important details. Use bullet points where helpful.",
        "label": "✦ Zane's Summary",
        "filename": "summary.txt",
    },
}

st.markdown('<div class="section-label">Mode</div>', unsafe_allow_html=True)
mode = st.radio(
    label="Mode",
    options=list(MODES.keys()),
    horizontal=True,
    label_visibility="collapsed",
    key="mode_select",
)

config = MODES[mode]

st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

user_input = st.text_area(
    label="Input",
    placeholder=config["placeholder"],
    height=180,
    label_visibility="collapsed",
    key="user_input",
)

char_count = len(user_input)
if char_count > 0:
    st.markdown(f'<div class="char-count">{char_count} characters</div>', unsafe_allow_html=True)

ask_clicked = st.button("⚡ Ask Zane", key="ask_btn")

if ask_clicked:
    if not user_input.strip():
        st.warning("Please enter something above before asking Zane.")
    else:
        with st.spinner("Thinking..."):
            try:
                prompt = f"{config['system']}\n\nUser input:\n\"\"\"\n{user_input.strip()}\n\"\"\""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                reply = response.text.strip()

                st.markdown(f'<div class="response-label">{config["label"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="response-card">{reply}</div>', unsafe_allow_html=True)

                st.markdown("<hr>", unsafe_allow_html=True)

                col1, col2 = st.columns([1, 1])
                with col1:
                    st.download_button(
                        label="Download as .txt",
                        data=reply,
                        file_name=config["filename"],
                        mime="text/plain",
                        key="download_btn",
                    )
                with col2:
                    if st.button("🔄 Try Again", key="regen_btn"):
                        st.rerun()

            except Exception as e:
                st.error(f"Something went wrong: {e}")
