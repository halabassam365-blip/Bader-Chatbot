"""Streamlit UI for the Bader coffee-shop chatbot (with saved chat history)."""
import json
import os
import time
import uuid
from pathlib import Path

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
CHATS_DIR = Path(__file__).parent / "chats"
CHATS_DIR.mkdir(exist_ok=True)

GREETING = "هلا والله! معك بدر، تفضل وش تحب أخدمك فيه؟ ☕"
QUICK = {
    "📍 الفروع": "وين فروعكم؟",
    "🕒 أوقات الدوام": "متى دوامكم؟",
    "📋 المنيو": "وش عندكم بالمنيو؟",
    "🎓 خصم الطلاب": "عندكم خصم للطلاب؟",
    "🎉 عربية القهوة": "أبي عربية قهوة لمناسبة",
}

st.set_page_config(page_title="بدر | خدمة العملاء", page_icon="☕", layout="wide")

# ====================== Styling ======================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');
    :root {
        --espresso:#2B1B12; --mocha:#4A2E1C; --caramel:#C08552;
        --cream:#F7F0E6; --latte:#EADBC8; --foam:#FFFBF5;
    }
    html, body, [class*="css"], .stMarkdown, textarea, button {
        font-family: 'Tajawal', sans-serif !important;
    }
    #MainMenu, footer, [data-testid="stDecoration"],
    [data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    header[data-testid="stHeader"] { background: transparent; }
    /* Keep the "open sidebar" button visible after the sidebar is collapsed */
    [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {
        display: flex !important; visibility: visible !important;
    }
    [data-testid="stExpandSidebarButton"] button, [data-testid="stSidebarCollapsedControl"] button {
        background: var(--espresso) !important; color: #fff !important; border-radius: 12px !important;
    }
    [data-testid="stExpandSidebarButton"] *, [data-testid="stSidebarCollapsedControl"] * { color: #fff !important; }
    [data-testid="stAppViewContainer"] { background: var(--cream); }
    [data-testid="stMain"] .block-container { max-width: 820px; padding-top: 1.2rem; }

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] { background: var(--espresso); direction: rtl; }
    [data-testid="stSidebar"] * { color: var(--latte); }
    .brand { display:flex; align-items:center; gap:10px; font-size:1.5rem; font-weight:800; color:#fff; margin:4px 0 14px; }
    .brand small { display:block; font-size:.7rem; font-weight:500; letter-spacing:2px; color:var(--caramel); }
    .side-title { font-size:.8rem; letter-spacing:1px; color:var(--caramel); margin:18px 0 6px; font-weight:700; }
    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,.06); border: none; color: var(--latte);
        border-radius: 12px; justify-content: flex-start; text-align: right;
        padding: .45rem .8rem; transition: .2s;
    }
    [data-testid="stSidebar"] .stButton > button:hover { background: rgba(192,133,82,.25); color:#fff; }
    [data-testid="stSidebar"] .stButton > button[kind="primary"],
    [data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
        background: var(--caramel); color: #fff; font-weight: 700; justify-content: center;
    }

    /* ---------- Header ---------- */
    .hero {
        direction: rtl; display:flex; justify-content:space-between; align-items:center;
        background: linear-gradient(135deg, var(--espresso), var(--mocha));
        border-radius: 20px; padding: 16px 22px; margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(43,27,18,.25);
    }
    .hero-l { display:flex; align-items:center; gap:14px; }
    .avatar {
        width:52px; height:52px; border-radius:50%; background: var(--caramel);
        display:flex; align-items:center; justify-content:center; font-size:1.6rem;
        box-shadow: 0 0 0 4px rgba(192,133,82,.35);
    }
    .hero h1 { margin:0; font-size:1.5rem; color:#fff; font-weight:800; }
    .hero p { margin:2px 0 0; color:var(--latte); font-size:.85rem; }
    .status { color:var(--latte); font-size:.85rem; display:flex; align-items:center; gap:6px; }
    .dot { width:9px; height:9px; border-radius:50%; display:inline-block; }
    .dot.on { background:#4ADE80; } .dot.off { background:#F87171; }

    /* ---------- Chat bubbles ---------- */
    [data-testid="stChatMessage"] {
        direction: rtl; text-align: right; border-radius: 18px; padding: 12px 16px;
        background: var(--foam); border: 1px solid var(--latte);
        box-shadow: 0 2px 8px rgba(43,27,18,.06); margin-bottom: 6px;
    }
    [data-testid="stChatMessage"]:has(.usr) { background: var(--mocha); border-color: var(--mocha); }
    [data-testid="stChatMessage"]:has(.usr) * { color: #fff !important; }
    .usr { display:none; }

    /* ---------- Input ---------- */
    [data-testid="stChatInput"] { direction: rtl; }
    [data-testid="stChatInput"] textarea { text-align: right; }
    [data-testid="stChatInput"] > div { border-radius: 16px; border: 1.5px solid var(--latte); background:#fff; }
    [data-testid="stChatInput"] > div:focus-within { border-color: var(--caramel); }

    /* ---------- Quick chips ---------- */
    .hint { direction: rtl; text-align:center; color:var(--mocha); margin:6px 0 10px; font-weight:500; }
    [data-testid="stMain"] .stButton > button {
        border-radius: 999px; border: 1.5px solid var(--caramel); background:#fff; color: var(--mocha);
        font-weight: 500; transition: .2s;
    }
    [data-testid="stMain"] .stButton > button:hover { background: var(--caramel); color:#fff; border-color: var(--caramel); }
    </style>
    """,
    unsafe_allow_html=True,
)


# ====================== Chat storage (JSON files in /chats) ======================
def chat_path(cid: str) -> Path:
    return CHATS_DIR / f"{cid}.json"


def new_chat() -> dict:
    return {"id": uuid.uuid4().hex[:8], "title": "محادثة جديدة", "updated": time.time(), "messages": []}


def save_chat(chat: dict) -> None:
    chat["updated"] = time.time()
    chat_path(chat["id"]).write_text(json.dumps(chat, ensure_ascii=False), encoding="utf-8")


def load_chat(cid: str):
    try:
        return json.loads(chat_path(cid).read_text(encoding="utf-8"))
    except Exception:
        return None


def list_chats() -> list:
    chats = []
    for p in CHATS_DIR.glob("*.json"):
        try:
            chats.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return sorted(chats, key=lambda c: c.get("updated", 0), reverse=True)


# ====================== Session setup ======================
if "chat" not in st.session_state:
    cid = st.query_params.get("chat")
    chat = load_chat(cid) if cid and cid.isalnum() else None
    st.session_state.chat = chat or new_chat()
    st.query_params["chat"] = st.session_state.chat["id"]


def start_new():
    st.session_state.chat = new_chat()
    st.query_params["chat"] = st.session_state.chat["id"]


def open_chat(cid: str):
    chat = load_chat(cid)
    if chat:
        st.session_state.chat = chat
        st.query_params["chat"] = cid


def remove_chat(cid: str):
    chat_path(cid).unlink(missing_ok=True)
    if st.session_state.chat["id"] == cid:
        start_new()


def ask_backend(messages: list) -> str:
    r = requests.post(f"{API_URL}/chat", json={"messages": messages}, timeout=60)
    r.raise_for_status()
    return r.json()["reply"]


def backend_online() -> bool:
    try:
        return bool(requests.get(f"{API_URL}/health", timeout=2).json().get("api_key_loaded"))
    except Exception:
        return False


chat = st.session_state.chat

# ====================== Sidebar ======================
with st.sidebar:
    st.markdown(
        '<div class="brand"><span>☕</span><div>بدر<small>COFFEE SUPPORT</small></div></div>',
        unsafe_allow_html=True,
    )
    st.button("＋  محادثة جديدة", on_click=start_new, use_container_width=True, type="primary")
    st.markdown('<div class="side-title">سجل المحادثات</div>', unsafe_allow_html=True)

    saved = [c for c in list_chats() if c.get("messages")]
    if not saved:
        st.caption("ما في محادثات محفوظة بعد")
    for c in saved:
        col1, col2 = st.columns([5, 1])
        mark = "● " if c["id"] == chat["id"] else ""
        col1.button(mark + c["title"], key=f"open_{c['id']}", on_click=open_chat,
                    args=(c["id"],), use_container_width=True)
        col2.button("🗑", key=f"del_{c['id']}", on_click=remove_chat, args=(c["id"],))

# ====================== Header ======================
online = backend_online()
st.markdown(
    f"""
    <div class="hero">
        <div class="hero-l">
            <div class="avatar">☕</div>
            <div><h1>بدر</h1><p>باريستا · خدمة العملاء</p></div>
        </div>
        <div class="status"><span class="dot {'on' if online else 'off'}"></span>{'متصل' if online else 'غير متصل'}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ====================== Messages ======================
with st.chat_message("assistant", avatar="☕"):
    st.markdown(GREETING)

for m in chat["messages"]:
    is_user = m["role"] == "user"
    with st.chat_message(m["role"], avatar="🙂" if is_user else "☕"):
        if is_user:
            st.markdown('<span class="usr"></span>', unsafe_allow_html=True)
        st.markdown(m["content"])

# Quick questions only on an empty chat
if not chat["messages"]:
    st.markdown('<div class="hint">أسئلة سريعة</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (label, q) in enumerate(QUICK.items()):
        if cols[i % 3].button(label, key=f"quick_{i}", use_container_width=True):
            st.session_state.pending = q

# ====================== Input ======================
prompt = st.chat_input("اكتب رسالتك لبدر...") or st.session_state.pop("pending", None)

if prompt:
    chat["messages"].append({"role": "user", "content": prompt})
    if len(chat["messages"]) == 1:
        chat["title"] = prompt[:32] + ("…" if len(prompt) > 32 else "")
    save_chat(chat)

    with st.chat_message("user", avatar="🙂"):
        st.markdown('<span class="usr"></span>', unsafe_allow_html=True)
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="☕"):
        with st.spinner("بدر يكتب..."):
            try:
                reply = ask_backend(chat["messages"])
            except Exception:
                reply = "عذراً، صار عندي خلل بسيط. جرب مرة ثانية بعد شوي."
    chat["messages"].append({"role": "assistant", "content": reply})
    save_chat(chat)
    st.rerun()
