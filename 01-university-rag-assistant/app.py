import streamlit as st
from src.rag_assistant import ask_assistant

st.set_page_config(page_title="University RAG Assistant", page_icon="🎓", layout="centered")

st.title("🎓 Horizon University RAG Assistant")
st.caption("Ask any question about the 2026–2027 Academic Policies & Student Handbook.")

with st.sidebar:
    st.header("Try Sample Questions")
    samples = [
        "How can I reschedule a final exam?",
        "What GPA do I need for the Dean's List?",
        "What is the tuition refund in Week 3?",
        "What are the AI usage levels in coursework?",
    ]
    for q in samples:
        if st.button(q, use_container_width=True):
            st.session_state["prefill"] = q

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask a question about the handbook...") or st.session_state.pop("prefill", None)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching handbook & generating answer..."):
            result = ask_assistant(prompt)
            st.markdown(result["answer"])

            if result["sources"]:
                with st.expander("📚 Retrieved Handbook Sources"):
                    for src in result["sources"]:
                        st.markdown(f"**Page {src['page']}** — Similarity: `{src['score']}` (`{src['chunk_id']}`)")
                        st.caption(src["text"][:300] + "...")

    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})