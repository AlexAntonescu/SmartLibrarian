import re, sys, json
from typing import Dict, Any
from openai import OpenAI
from src.config import settings
from src.rag import retrieve
from src.tools import get_summary_by_title
BAD_WORDS = {"prost", "idiot", "jignire", "urât", "discriminare"}  # exemplu minimal

def is_offensive(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in BAD_WORDS)

def build_system_prompt() -> str:
    return (
        "Ești Smart Librarian, un asistent care recomandă cărți. "
        "Folosești contextul RAG (liste de cărți + descrieri scurte) pentru a propune un TITLU clar. "
        "După ce alegi titlul, îți voi da acces la un tool local pentru rezumat complet. "
        "Răspunde concis, în română, și justifică legătura dintre cerința userului și titlul ales."
    )

def format_context(rag_results) -> str:
    lines = []
    for i, (title, doc) in enumerate(rag_results, 1):
        lines.append(f"[{i}] {title}: {doc}")
    return "\n".join(lines)

def call_llm_with_tool(user_message: str, rag_context: str) -> Dict[str, Any]:
    client = OpenAI(api_key=settings.openai_api_key)
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_summary_by_title",
                "description": "Returnează rezumatul complet pentru un titlu exact de carte.",
                "parameters": {
                    "type": "object",
                    "properties": {"title": {"type": "string"}},
                    "required": ["title"],
                },
            },
        }
    ]
    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user", "content": user_message},
        {
            "role": "system",
            "content": f"Context RAG (top rezultate):\n{rag_context}\n"
                       "Alege un TITLU exact din contextul de mai sus dacă se potrivește."
        },
    ]
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=0.3,
        tools=tools,
        tool_choice="auto",
    )
    return resp.model_dump()

def run_cli():
    print("Smart Librarian (CLI). Scrie întrebarea ta. Ctrl+C pentru ieșire.")
    while True:
        try:
            user_message = input("> ").strip()
            if not user_message:
                continue
            if is_offensive(user_message):
                print("Te rog formulează politicos. Pot ajuta cu recomandări de cărți.")
                continue

            rag_results = retrieve(user_message)
            rag_context = format_context(rag_results)
            raw = call_llm_with_tool(user_message, rag_context)

            # Tool calling
            choice = raw["choices"][0]
            msg = choice["message"]
            title = None
            final_text = msg.get("content", "") or ""

            if "tool_calls" in msg and msg["tool_calls"]:
                for tc in msg["tool_calls"]:
                    if tc["type"] == "function" and tc["function"]["name"] == "get_summary_by_title":
                        args = json.loads(tc["function"]["arguments"] or "{}")
                        title = args.get("title")
                        if title:
                            summary = get_summary_by_title(title)
                            if summary:
                                final_text += f"\n\nRezumat pentru **{title}**:\n{summary}"
                            else:
                                final_text += f"\n\n(Rezumat pentru **{title}** nu a fost găsit local.)"

            print(final_text or "(fără răspuns)")
        except KeyboardInterrupt:
            print("\nLa revedere!")
            sys.exit(0)

if __name__ == "__main__":
    run_cli()
