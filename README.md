# Smart Librarian — RAG + Tool Calling

Un chatbot care recomandă cărți pe baza intereselor utilizatorului, folosind **OpenAI GPT + RAG (ChromaDB)**
și apoi completează recomandarea cu un **rezumat detaliat** obținut printr-un **tool local** (`get_summary_by_title`).

## Ce face
- Încarcă 10+ rezumate în ChromaDB (vector store persistent)
- Folosește embeddings OpenAI (`text-embedding-3-small`)
- RAG: caută semantic cărți după teme/chei (ex: *prieteni*, *magie*, *război*)
- Chat complet care:
  - primește întrebări de tip „Vreau o carte despre prietenie și magie”
  - recuperează context din vector store
  - propune **un titlu**
  - apelează automat tool-ul `get_summary_by_title(title)` și afișează rezumatul complet
- (Opțional) Filtru de limbaj nepotrivit (mesaje ofensatoare nu sunt trimise la LLM)
- (Opțional) Text-to-Speech (gTTS) pentru recomandare + rezumat
- UI: **CLI** sau **Streamlit**

## Structură
```
smart_librarian/
  book_summaries.md
  requirements.txt
  .env.example
  src/
    config.py
    data_loader.py
    tools.py
    rag.py
    chatbot_cli.py
    chatbot_streamlit.py
```

## Setup rapid
1. **Python 3.10+** recomandat.
2. Instalează dependențe:
   ```bash
   pip install -r requirements.txt
   ```
3. Setează cheia OpenAI în variabila de mediu sau `.env` (NU pune cheia în cod):
   - Linux/macOS:
     ```bash
     export OPENAI_API_KEY="..."
     ```
   - Windows (PowerShell):
     ```powershell
     setx OPENAI_API_KEY "..."
     ```
   - Sau copie `.env.example` -> `.env` și completează.
4. Inițializează baza de date vectorială (o face automat la prima rulare).

## Rulare
### CLI
```bash
python -m src.chatbot_cli
```
Exemple:
- `Vreau o carte despre libertate și control social.`
- `Ce-mi recomanzi dacă iubesc poveștile fantastice?`
- `Ce este 1984?`

### Streamlit
```bash
streamlit run src/chatbot_streamlit.py
```

## Notițe
- Vector store: **ChromaDB** cu persistență în `.chroma/` local.
- Dacă vrei să refaci colecția de la zero, șterge folderul `.chroma/`.
- Model chat default: `gpt-4o-mini` (poți schimba în `config.py`).

## Securitate
- **Nu** comiteți cheia în repo. Folosiți `.env` sau variabile de mediu.

