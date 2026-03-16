import streamlit as st
import google.generativeai as genai

# 1. Page Config
st.set_page_config(page_title="Zane.ai", layout="wide")

# 2. Simple Connection (No 'if' checks to block the preview)
try:
    # It will look for the key but won't "Stop" the app if it's missing
    api_key = st.secrets.get("GEMINI_API_KEY", "MISSING")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
except:
    st.warning("AI is offline. Add your key to make it work.")

# 3. Sidebar Menu (The 6 dashboards you wanted)
with st.sidebar:
    st.title("💎 ZANE.AI")
    menu = st.selectbox("GO TO", ["Universal Scout", "Outreach Closer", "Competitor Watch", "Content Catalyst", "Pitch Maker", "Settings"])

# 4. The Dashboard
st.header(f"⚡ {menu}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Ask Zane anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    
    with st.chat_message("assistant"):
        try:
            response = model.generate_content(prompt)
            st.write(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except:
            st.error("I can't answer yet. Please check your API Key in Streamlit Secrets.")
