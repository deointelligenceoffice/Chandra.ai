import streamlit as st
import google.generativeai as genai

# --- APP CONFIG ---
st.set_page_config(page_title="Zane.ai", layout="wide", initial_sidebar_state="collapsed")

# Custom Glassmorphic CSS
st.markdown("""
    <style>
    .stApp { background-color: #050505; color: #E0E0E0; }
    [data-testid="stSidebar"] { background-color: rgba(20, 20, 20, 0.95); border-right: 1px solid #333; }
    .stButton>button { background: linear-gradient(45deg, #1a1a1a, #333); color: gold; border: 1px solid #444; border-radius: 8px; }
    </style>
    """, unsafe_allow_html=True)

# --- AI SETUP ---
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    model = genai.GenerativeModel('gemini-1.5-flash')
except:
    st.error("Check your Streamlit Secrets for the API Key!")

# --- SIDEBAR MENU ---
with st.sidebar:
    st.title("💎 ZANE.AI")
    st.markdown("---")
    # Horizontal-style navigation using a selectbox for a cleaner look
    menu = st.selectbox("CHOOSE YOUR TOOL", 
        ["Universal Scout", "Outreach Closer", "Competitor Watch", "Content Catalyst", "Pitch Maker", "Settings"])
    
    st.markdown("###")
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# --- MAIN DASHBOARD ---
st.subheader(f"⚡ {menu}")

if menu != "Settings":
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # System prompts for each tool
    system_hints = {
        "Universal Scout": "Market research and trend analysis mode.",
        "Outreach Closer": "Sales script and cold outreach mode.",
        "Competitor Watch": "Spying on market rivals and strategy mode.",
        "Content Catalyst": "Viral hooks and SEO content mode.",
        "Pitch Maker": "High-ticket investor pitch and deck mode."
    }

    # Chat UI
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Start typing your request..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            full_prompt = f"System: {system_hints[menu]}\nUser: {prompt}"
            response = model.generate_content(full_prompt)
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})

else:
    # Settings Tab
    st.info("System is running on Gemini 1.5 Flash. Connection: Active.")
    st.write("Ensure your 'logo.png' is in the root folder to see it in the sidebar.")
