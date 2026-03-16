import streamlit as st
import google.generativeai as genai
import os
import datetime

# --- LOGO LINK ---
LOGO_URL = "https://i.postimg.cc/ZRt74rbz/IMG-20260316-053741.png"

# 1. Page Config
st.set_page_config(
    page_title="Zane.ai", 
    page_icon=LOGO_URL, 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- PRO UI STYLING (Hamburger Menu + Dark Sidebar + Background) ---
st.markdown(
    f"""
    <style>
    /* 1. Main Background Logo */
    .stApp {{
        background-image: url("{LOGO_URL}");
        background-attachment: fixed;
        background-size: 400px;
        background-repeat: no-repeat;
        background-position: center;
        background-blend-mode: overlay;
    }}
    .stApp::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background-color: rgba(255, 255, 255, 0.94);
        z-index: -1;
    }}
    
    /* 2. Professional Dark Sidebar */
    [data-testid="stSidebar"] {{
        background-color: #111111 !important;
        border-right: 1px solid #333333;
    }}
    [data-testid="stSidebar"] * {{
        color: white !important;
    }}

    /* 3. TRANSFORM ARROW TO HAMBURGER (☰) */
    button[kind="headerNoContext"] svg {{
        display: none; /* Hide the arrow */
    }}
    button[kind="headerNoContext"]::before {{
        content: "☰";
        color: #111111; /* Visible lines on main page */
        font-size: 26px;
        font-weight: bold;
        display: block;
    }}
    /* Menu lines turn white when sidebar is open */
    [data-sidebar-state="expanded"] button[kind="headerNoContext"]::before {{
        color: white;
    }}
    </style>
    
    <head>
        <link rel="apple-touch-icon" href="{LOGO_URL}">
        <link rel="icon" sizes="192x192" href="{LOGO_URL}">
    </head>
    """,
    unsafe_allow_html=True
)

# --- 2. THE STICKY LOGIN SYSTEM ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def login_screen():
    if st.session_state.authenticated:
        return
    st.title("🔐 Zane.ai Secure Access")
    st.image(LOGO_URL, width=100)
    user = st.text_input("Your Name", key="login_user").strip()
    password = st.text_input("Master Password", type="password", key="login_pass")
    if st.button("Sign In"):
        if password == "zane_official_2026" and len(user) > 1:
            st.session_state.authenticated = True
            st.session_state.user_name = user
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open("usage_log.txt", "a") as f:
                f.write(f"LOGIN: {user} | TIME: {now}\n")
            st.rerun()
        else:
            st.error("❌ Invalid Credentials")
    st.stop()

login_screen()

# --- 3. API & MODEL SETUP ---
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite-preview",
        system_instruction="You are Zane.ai. RISHAV RAJ is your CEO. Focus on scouting and pitching."
    )
else:
    st.error("API Key Missing!")
    st.stop()

# --- 4. SIDEBAR MENU ---
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.title("📂 MENU")
    st.success(f"Verified: {st.session_state.user_name}")
    st.divider()
    
    choice = st.radio(
        "SELECT TASK", 
        [
            "🔍 Universal Scout", 
            "✉️ Outreach Closer", 
            "📊 Competitor Watch", 
            "🚀 Content Catalyst", 
            "🎤 Pitch Maker", 
            "⚙️ Settings"
        ]
    )
    
    st.divider()
    st.markdown("Ownership")
    st.write("**FOUNDER & CEO:** RISHAV RAJ")
    st.write("ZANE.AI: PARTNER FOR YOUR WORK")
    st.caption("© 2026 Zane.ai | Official Release")
    
    if st.button("🚪 LOGOUT"):
        st.session_state.authenticated = False
        st.session_state.user_name = ""
        st.rerun()

# --- 5. MAIN INTERFACE ---
if choice == "⚙️ Settings":
    st.header("⚙️ Official Certification")
    with st.expander("📜 Digital Certificate of Ownership", expanded=True):
        st.write(f"**Legal Owner:** RISHAV RAJ")
        st.write(f"**Authorized User:** {st.session_state.user_name}")
    with st.expander("🚀 Founder's Vision"):
        st.write("Empowering entrepreneurs with the future of AI-driven deals.")
    with st.expander("🔒 Privacy & Legal"):
        st.write("All session data is encrypted and property of RISHAV RAJ.")

else:
    st.header(f"{choice}")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if prompt := st.chat_input(f"Using {choice}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            try:
                full_prompt = f"Mode: {choice}. Request: {prompt}"
                response = model.generate_content(full_prompt, stream=True)
                def stream_text():
                    for chunk in response:
                        if chunk.text: yield chunk.text
                full_response = st.write_stream(stream_text())
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {e}")