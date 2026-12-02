"""Streamlit UI for the Bader coffee-shop chatbot."""
import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="بدر | الدعم", page_icon="☕", layout="centered")

# ---------- Styling (RTL + coffee theme) ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');
    html, body, [class*="css"], .stMarkdown, .stChatMessage, textarea {
        font-family: 'Tajawal', sans-serif !important;
    }
    .block-container { max-width: 760px; padding-top: 1.5rem; }
    .stChatMessage { direction: rtl; text-align: right; border-radius: 16px; }
    .stChatInput textarea { direction: rtl; text-align: right; }
    .header {
        direction: rtl; text-align: center; padding: 18px;
        border-radius: 18px; margin-bottom: 12px;
        background: linear-gradient(135deg, #6f4e37, #a47551); color: #fff;
    }
    .header h1 { margin: 0; font-size: 1.8rem; color: #fff; }
    .header p { margin: 4px 0 0; opacity: .9; }
    </style>
    <div class="header">
        <h1>☕ بدر</h1>
        <p>باريستا القهوة — حياك الله، كيف أقدر أخدمك؟</p>
    </div>
    """,
    unsafe_allow_html=True,
)

GREETING = "هلا والله! معك بدر، تفضل وش تحب أخدمك فيه؟ ☕"

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": GREETING}]


def ask_backend(messages):
    # The greeting is UI-only; don't send it as model history.
    payload = [m for m in messages if m["content"] != GREETING]
    r = requests.post(f"{API_URL}/chat", json={"messages": payload}, timeout=60)
    r.raise_for_status()
    return r.json()["reply"]


# ---------- Sidebar ----------
with st.sidebar:
    st.header("☕ Bader")
    if st.button("🗑️ New chat", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": GREETING}]
        st.rerun()
    st.caption("Quick questions")
    quick = {
        "📍 Branches": "وين فروعكم؟",
        "🕒 Working hours": "متى دوامكم؟",
        "📋 Menu": "وش عندكم بالمنيو؟",
        "🎓 Student discount": "عندكم خصم للطلاب؟",
        "🎉 Catering cart": "أبي عربية قهوة لمناسبة",
    }
    for label, q in quick.items():
        if st.button(label, use_container_width=True):
            st.session_state.pending = q
    st.divider()
    try:
        ok = requests.get(f"{API_URL}/health", timeout=3).json().get("api_key_loaded")
        st.success("Backend connected" if ok else "Backend up, API key missing")
    except Exception:
        st.error("Backend offline")

# ---------- Chat ----------
for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="☕" if m["role"] == "assistant" else "🙂"):
        st.markdown(m["content"])

user_input = st.chat_input("اكتب رسالتك هنا...") or st.session_state.pop("pending", None)

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🙂"):
        st.markdown(user_input)
    with st.chat_message("assistant", avatar="☕"):
        with st.spinner("بدر يكتب..."):
            try:
                reply = ask_backend(st.session_state.messages)
            except Exception:
                reply = "عذراً، صار عندي خلل بسيط. جرب مرة ثانية بعد شوي."
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
