import streamlit as st
import google.generativeai as genai

# 1. Setup Page
st.set_page_config(page_title="Zane.ai", layout="wide")

# 2. Handle API Key Safely
if "GEMINI_API_KEY" not in st.secrets:
    st.error("CRITICAL ERROR: GEMINI_API_KEY is missing from Streamlit Secrets.")
    st.stop() # Stops the app here so you don't get the 'model' error later

# 3. Initialize AI
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel('gemini-1.5-flash')

# 4. Sidebar Menu
with st.sidebar:
    st.title("💎 ZANE.AI")
    menu = st.selectbox("MENU", ["Universal Scout", "Outreach Closer", "Competitor Watch", "Content Catalyst", "Pitch Maker", "Settings"])
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# 5. Chat Interface
st.header(f"⚡ {menu}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input("Type here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # This line will now work because 'model' is guaranteed to exist above
        response = model.generate_content(prompt)
        st.markdown(response.text)
        st.session_state.messages.append({"role": "assistant", "content": response.text})
