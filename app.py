import os
import streamlit as st
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

st.set_page_config(
    page_title="Zane.ai — Lead Response Generator",
    page_icon="⚡",
    layout="centered",
)

st.markdown("""
<style>
    /* Hide default Streamlit header/footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* App header */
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

    /* Generate button */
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

    /* Divider */
    hr {
        border-color: #1e2a3a !important;
        margin: 1.5rem 0 !important;
    }

    /* Character counter */
    .char-count {
        font-size: 0.78rem;
        color: #555;
        text-align: right;
        margin-top: -0.8rem;
        margin-bottom: 0.6rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="zane-header">
    <div class="zane-title">⚡ Zane.ai</div>
    <div class="zane-subtitle">Paste a social media post — get a vibeable lead response instantly.</div>
</div>
""", unsafe_allow_html=True)

post_text = st.text_area(
    label="Social Media Post",
    placeholder="Paste a LinkedIn, Twitter/X, Instagram, or any social post here...",
    height=180,
    label_visibility="collapsed",
    key="post_input",
)

char_count = len(post_text)
if char_count > 0:
    st.markdown(f'<div class="char-count">{char_count} characters</div>', unsafe_allow_html=True)

generate_clicked = st.button("⚡ Generate Lead Response", key="generate_btn")

if generate_clicked:
    if not post_text.strip():
        st.warning("Please paste a social media post above before generating a response.")
    else:
        with st.spinner("Crafting your response..."):
            try:
                prompt = f"""You are Zane, a sharp and personable sales outreach specialist. 
Your job is to write a short, authentic, and engaging lead response to a social media post.

Guidelines:
- Sound human, warm, and genuinely interested — not salesy or robotic
- Reference something specific from the post to show you actually read it
- Keep it concise (2–4 sentences max)
- End with a soft, curiosity-driven call to action or question
- Match the energy/vibe of the original post (professional, casual, enthusiastic, etc.)
- Do NOT use generic openers like "Great post!" or "I loved this!"

Social media post:
\"\"\"
{post_text.strip()}
\"\"\"

Write only the lead response message, nothing else."""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                reply = response.text.strip()

                st.markdown('<div class="response-label">✦ Your Lead Response</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="response-card">{reply}</div>', unsafe_allow_html=True)

                st.markdown("<hr>", unsafe_allow_html=True)

                col1, col2 = st.columns([1, 1])
                with col1:
                    st.download_button(
                        label="Download as .txt",
                        data=reply,
                        file_name="lead_response.txt",
                        mime="text/plain",
                        key="download_btn",
                    )
                with col2:
                    if st.button("🔄 Regenerate", key="regen_btn"):
                        st.rerun()

            except Exception as e:
                st.error(f"Something went wrong: {e}")
