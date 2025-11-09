# config.py
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()  # local dev. On Render/Railway the env comes from the platform.

def _get(name: str, default: Optional[str] = None, required: bool = False) -> str:
    val = os.getenv(name, default)
    if required and not val:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return val

# ---- App / Server
PORT = int(_get("PORT", "5050"))
FLASK_ENV = _get("FLASK_ENV", "development")
SESSION_SECRET = _get("SESSION_SECRET", "dev_secret")

# ---- Database & Cache
DATABASE_URL = _get("DATABASE_URL", "sqlite:///aeo_optimizer.db")
REDIS_URL = _get("REDIS_URL")  # optional

# ---- Telemetry
SENTRY_DSN = _get("SENTRY_DSN")

# ---- Reddit (mark user agent required if you always hit Reddit)
REDDIT_CLIENT_ID = _get("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = _get("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = _get("REDDIT_USER_AGENT", "optivise-mvp/0.1")

# ---- LLM Providers (use whichever you call)
OPENAI_API_KEY = _get("OPENAI_API_KEY")
GROQ_API_KEY = _get("GROQ_API_KEY")
ANTHROPIC_API_KEY = _get("ANTHROPIC_API_KEY")
GEMINI_API_KEY = _get("GEMINI_API_KEY")
XAI_API_KEY = _get("XAI_API_KEY")
DEEPSEEK_API_KEY = _get("DEEPSEEK_API_KEY")

# ---- Search
GOOGLE_API_KEY = _get("GOOGLE_API_KEY")
GOOGLE_CSE_ID = _get("GOOGLE_CSE_ID")
SERPAPI_API_KEY = _get("SERPAPI_API_KEY")

# ---- Integrations
X_BEARER_TOKEN = _get("X_BEARER_TOKEN")
YOUTUBE_API_KEY = _get("YOUTUBE_API_KEY")
SLACK_WEBHOOK_URL = _get("SLACK_WEBHOOK_URL")

# ---- Scraping proxies
SCRAPERAPI_KEY = _get("SCRAPERAPI_KEY")
ZYTE_API_KEY = _get("ZYTE_API_KEY")

