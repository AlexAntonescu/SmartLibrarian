import streamlit as st
import json
from openai import OpenAI
from src.config import settings
from src.rag import retrieve
from src.tools import get_summary_by_title

st.set_page_config(page_title="Smart Librarian", layout="centered")

st.title("📚 Smart Librarian — RAG + Tool")
st.caption("Recomandări de cărți cu RAG (ChromaDB) + rezumat via tool local")

user_message = st.text_input("Întreabă-mă:", placeholder="Vreau o carte despre prietenie și magie")
enable_tts = st.checkbox("Text-to-Speech (gTTS)", value=settings.enable_tts)

def is_offensive(text: str) -> bool:
    BAD_WORDS = {"prost", "idiot", "jignire", "urât", "discriminare"}
    low = text.lower()
    return any(w in low for w in BAD_WORDS)

def speak(text: str):
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang="ro")
        path = "recommendation.mp3"
        tts.save(path)
        st.audio(path, format="audio/mp3")
    except Exception as e:
        st.warning(f"TTS indisponibil: {e}")

def build_system_prompt() -> str:
    return (
        "Ești Smart Librarian, un asistent care recomandă cărți. "
        "Folosești contextul RAG (liste de cărți + descrieri scurte) pentru a propune un TITLU clar. "
        "După ce alegi titlul, ai acces la un tool local pentru rezumat complet. "
        "Răspunde concis, în română."
    )

if st.button("Recomandă") and user_message:
    if is_offensive(user_message):
        st.error("Te rog formulează politicos. Mesajul conține limbaj nepotrivit.")
        st.stop()

    with st.spinner("Caut în colecție..."):
        rag_results = retrieve(user_message)
        context_text = "\n".join([f"- {t}: {d[:180]}..." for t, d in rag_results])

    with st.expander("Context RAG"):
        st.write(context_text or "(gol)")

    client = OpenAI(api_key=settings.openai_api_key)
    tools = [{
        "type": "function",
        "function": {
            "name": "get_summary_by_title",
            "description": "Returnează rezumatul complet pentru un titlu exact de carte.",
            "parameters": {"type":"object","properties":{"title":{"type":"string"}},"required":["title"]}
        }
    }]
    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user", "content": user_message},
        {"role": "system", "content": f"Context RAG:\n{context_text}"}
    ]

    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=0.3,
        tools=tools,
        tool_choice="auto",
    )

    msg = resp.choices[0].message
    answer = msg.content or ""

    title = None
    if msg.tool_calls:
        for tc in msg.tool_calls:
            if tc.type == "function" and tc.function.name == "get_summary_by_title":
                args = json.loads(tc.function.arguments or "{}")
                title = args.get("title")

    st.markdown(answer)

    if title:
        summary = get_summary_by_title(title)
        if summary:
            st.markdown(f"### Rezumat pentru **{title}**")
            st.write(summary)
            if enable_tts:
                speak(f"Recomandarea mea este {title}. {summary}")
        else:
            st.info(f"Nu am găsit local rezumatul pentru *{title}*.")
