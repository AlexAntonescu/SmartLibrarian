from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    embed_model: str = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
    chroma_dir: str = os.getenv("CHROMA_DIR", ".chroma")
    collection_name: str = os.getenv("COLLECTION_NAME", "book_summaries")
    top_k: int = int(os.getenv("TOP_K", "4"))
    enable_tts: bool = os.getenv("ENABLE_TTS", "false").lower() == "true"

settings = Settings()

if not settings.openai_api_key:
    print("[WARN] OPENAI_API_KEY nu este setată. Seteaz-o în .env sau variabilă de mediu.")
