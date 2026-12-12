import streamlit as st
import storage
from assistant import get_answer

st.set_page_config(page_title="ИИ-ассистент МГТУ", page_icon="🏛️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Century+Gothic:wght@400;700&display=swap');
    html, body, [class*="css"] { font-family: 'Century Gothic', sans-serif; }
    
    .block-container { padding-top: 1rem !important; padding-bottom: 1rem; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* ЗАКРЕПЛЕНИЕ ШАПКИ */
    [data-testid="stAppViewContainer"] > .main {
        overflow: auto !important;
    }
    .st-key-sticky_header {
        position: -webkit-sticky !important;
        position: sticky !important;
        top: 0 !important;
        z-index: 99999 !important;
        background-color: #ffffff !important; 
        padding-top: 10px !important;
        padding-bottom: 10px !important;
        margin-top: -10px !important;
    }

    /* ДИЗАЙН ШАПКИ */
    .hero {
        display: flex; align-items: center; gap: 20px; 
        padding: 1.2rem 2rem; 
        background: linear-gradient(135deg, #003399 0%, #1C4EB3 100%);
        border-radius: 16px; 
        box-shadow: 0 4px 15px rgba(0, 51, 153, 0.3);
        margin: 0;
    }
    /* ВОЗВРАЩАЕМ КРАСИВУЮ ИКОНКУ */
    .hero-logo { 
        width: 60px; height: 60px; 
        background: #FFFFFF; 
        border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
        font-size: 2rem; 
        font-family: 'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif;
    }
    .hero-title { color: #FFFFFF !important; font-size: 2rem; font-weight: 700; margin: 0; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); }
    .hero-subtitle { color: #FFFFFF !important; opacity: 0.9; font-size: 0.9rem; margin: 0.2rem 0 0 0; }

    /* СООБЩЕНИЯ */
    .stChatMessage { border-radius: 12px !important; padding: 1rem 1.2rem !important; margin-bottom: 0.8rem !important; box-shadow: 0 2px 6px rgba(0,0,0,0.05); border-left: 4px solid #003399 !important; }
    
    /* ИСТОЧНИКИ */
    .source-badge { display: inline-block; background: #F5F5F5; border: 1px solid #003399; color: #003399 !important; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; margin: 3px 4px 3px 0; font-weight: 600; }

    /* САЙДБАР */
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #003399 0%, #001F66 100%); }
    [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] p, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] span { color: #FFFFFF !important; }
    [data-testid="stSidebar"] .stButton button { background-color: rgba(255,255,255,0.1) !important; color: #FFFFFF !important; border: 1px solid rgba(255,255,255,0.3) !important; text-align: left !important; }
    [data-testid="stSidebar"] .stButton button:hover { background-color: rgba(255,255,255,0.25) !important; border-color: #D4AF37 !important; }
    
    .stChatInput { border-radius: 12px !important; border: 2px solid #D4AF37 !important; }
</style>
""", unsafe_allow_html=True)

# Шапка в контейнере
with st.container(key="sticky_header"):
    st.markdown("""
    <div class="hero">
        <div class="hero-logo">🏛️</div>
        <div>
            <h1 class="hero-title">ИИ-ассистент МГТУ</h1>
            <p class="hero-subtitle">Официальный помощник студента • МГТУ им. Г.И. Носова</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

def _switch_chat(chat_id: str):
    st.session_state.chat_id = chat_id
    st.session_state.chat = storage.load_chat(chat_id)

if "chat_id" not in st.session_state:
    chats = storage.list_chats()
    if chats: st.session_state.chat_id = chats[0]["id"]
    else:
        new_id, new_data = storage.new_chat()
        storage.save_chat(new_id, new_data)
        st.session_state.chat_id = new_id
    st.session_state.chat = storage.load_chat(st.session_state.chat_id)

with st.sidebar:
    st.markdown("### 💬 Ваши чаты")
    if st.button("➕ Создать новый чат", use_container_width=True):
        new_id, new_data = storage.new_chat()
        storage.save_chat(new_id, new_data)
        _switch_chat(new_id)
        st.rerun()

    for c in storage.list_chats():
        cols = st.columns([0.8, 0.2])
        with cols[0]:
            marker = "🟢 " if c["id"] == st.session_state.chat_id else "⚪ "
            if st.button(f"{marker}{c['title']}", key=f"open_{c['id']}", use_container_width=True):
                _switch_chat(c["id"])
                st.rerun()
        with cols[1]:
            if st.button("🗑", key=f"del_{c['id']}"):
                storage.delete_chat(c["id"])
                if c["id"] == st.session_state.chat_id:
                    rem = storage.list_chats()
                    if rem: _switch_chat(rem[0]["id"])
                    else:
                        n_id, n_data = storage.new_chat()
                        storage.save_chat(n_id, n_data)
                        _switch_chat(n_id)
                st.rerun()

messages = st.session_state.chat["messages"]

if not messages:
    st.info("👋 Здравствуйте! Задайте вопрос или выберите один из популярных ниже.")
    col1, col2, col3 = st.columns(3)
    if col1.button("🎓 Какие бывают стипендии?"): st.session_state.temp_prompt = "Какие бывают стипендии?"; st.rerun()
    if col2.button("📚 Как перевестись на бюджет?"): st.session_state.temp_prompt = "Как перевестись на бюджет?"; st.rerun()
    if col3.button("🏠 Документы для общежития"): st.session_state.temp_prompt = "Какие документы нужны для общежития?"; st.rerun()

for msg in messages:
    with st.chat_message(msg["role"], avatar="🧑‍🎓" if msg["role"]=="user" else "🏛️"):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander(f"📚 Источники ({len(msg['sources'])})", expanded=False):
                for i, src in enumerate(msg["sources"], 1):
                    st.markdown(f"**{i}. {src['title']}** ({src.get('doc_id', '')})")
                    if src.get("text"):
                        st.caption(f"*Цитата из документа:*\n\n> {src['text'][:300]}...")
                    st.divider()

prompt = st.chat_input("Задайте ваш вопрос...")
if "temp_prompt" in st.session_state:
    prompt = st.session_state.pop("temp_prompt")

if prompt:
    if not messages:
        st.session_state.chat["title"] = (prompt[:30] + "...") if len(prompt) > 30 else prompt
    
    messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🏛️"):
        with st.spinner("🔍 Ищу в документах МГТУ..."):
            try:
                result = get_answer(prompt, top_k=6) 
                answer = result["answer"]
                sources = result["sources"]
                no_info = result["no_info"]
            except Exception as e:
                answer = f"⚠️ Ошибка: {e}"
                sources, no_info = [], False

        st.markdown(answer)
        if no_info:
            st.caption("ℹ️ В базе знаний нет ответа или тема ограничена фильтрами безопасности.")
        elif sources:
            with st.expander(f"📚 Источники ({len(sources)})", expanded=False):
                for i, src in enumerate(sources, 1):
                    st.markdown(f"**{i}. {src['title']}** ({src.get('doc_id', '')})")
                    if src.get("text"):
                        st.caption(f"*Цитата из документа:*\n\n> {src['text'][:300]}...")
                    st.divider()

    messages.append({"role": "assistant", "content": answer, "sources": sources})
    storage.save_chat(st.session_state.chat_id, st.session_state.chat)
