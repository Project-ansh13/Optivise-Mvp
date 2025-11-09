# API Keys Configuration Analysis

## Summary
This document lists all API keys supported by the codebase and which platforms can be used.

## Current Status
- **No .env file found** - API keys need to be configured either via:
  - Environment variables (system level)
  - A `.env` file (create from `env.example`)
  - Platform environment variables (Render/Railway/etc.)

## Supported Platforms & API Keys

### 1. LLM Providers (AI/ML)
These are used for question generation, analysis, and AI-powered features:

| Platform | API Key Variable | Status | Used In |
|----------|------------------|--------|---------|
| **OpenAI** | `OPENAI_API_KEY` | ❌ Not Configured | `llm_integrations.py`, multiple collectors |
| **Groq** | `GROQ_API_KEY` | ❌ Not Configured | `llm_integrations.py`, `daily_data_collector_groq.py` |
| **Anthropic (Claude)** | `ANTHROPIC_API_KEY` | ❌ Not Configured | `llm_integrations.py` |
| **Google Gemini** | `GEMINI_API_KEY` | ❌ Not Configured | `llm_integrations.py`, `beauty_data_collector_gemini.py`, `daily_data_collector_gemini.py` |
| **X.AI (Grok)** | `XAI_API_KEY` | ❌ Not Configured | `llm_integrations.py` |
| **DeepSeek** | `DEEPSEEK_API_KEY` | ❌ Not Configured | `llm_integrations.py` |

**Note:** 
- `config.py` defines: OPENAI_API_KEY, GROQ_API_KEY, ANTHROPIC_API_KEY
- `llm_integrations.py` also reads directly from `os.environ` for: GEMINI_API_KEY, XAI_API_KEY, DEEPSEEK_API_KEY (not in config.py)
- This inconsistency means some keys work via config, others only via environment variables
- Recommendation: Add missing keys to `config.py` for consistency

### 2. Data Sources
Used for collecting questions, discussions, and social media data:

| Platform | API Key Variables | Status | Used In |
|----------|-------------------|--------|---------|
| **Reddit** | `REDDIT_CLIENT_ID`<br>`REDDIT_CLIENT_SECRET`<br>`REDDIT_USER_AGENT` | ❌ Not Configured | `reddit_integration.py`, `config.py` |
| **Google Search** | `GOOGLE_API_KEY`<br>`GOOGLE_CSE_ID` | ❌ Not Configured | `config.py` |
| **SerpAPI** | `SERPAPI_API_KEY` | ❌ Not Configured | `config.py` |
| **Twitter/X** | `X_BEARER_TOKEN` | ❌ Not Configured | `config.py` |
| **YouTube** | `YOUTUBE_API_KEY` | ❌ Not Configured | `config.py` |

### 3. Scraping Services
Used for web scraping and data collection:

| Platform | API Key Variable | Status | Used In |
|----------|------------------|--------|---------|
| **ScraperAPI** | `SCRAPERAPI_KEY` | ❌ Not Configured | `config.py` |
| **Zyte** | `ZYTE_API_KEY` | ❌ Not Configured | `config.py` |

### 4. Other Services
Additional integrations and monitoring:

| Platform | API Key Variable | Status | Used In |
|----------|------------------|--------|---------|
| **Slack** | `SLACK_WEBHOOK_URL` | ❌ Not Configured | `config.py` |
| **Sentry** | `SENTRY_DSN` | ❌ Not Configured | `config.py`, `app.py` |

## Configuration Files

### `config.py`
- Central configuration file that reads from environment variables
- Uses `python-dotenv` to load `.env` file locally
- On production platforms (Render/Railway), reads from platform environment variables

### `env.example`
- Template file showing all available API keys
- Copy to `.env` and fill in your keys

### Key Files Using API Keys
1. **`llm_integrations.py`** - LLM provider integrations (reads from `os.environ`)
2. **`reddit_integration.py`** - Reddit API integration (reads from `os.environ`)
3. **`config.py`** - Central config (reads from environment via `dotenv`)
4. **Various data collectors** - Use LLM and Reddit APIs

## How to Configure

### Option 1: Create `.env` file
```bash
cp env.example .env
# Edit .env and add your API keys
```

### Option 2: Set environment variables
```bash
export OPENAI_API_KEY="your-key-here"
export GROQ_API_KEY="your-key-here"
# etc.
```

### Option 3: Platform-specific (Render/Railway)
Set environment variables in your platform's dashboard.

## Recommended Minimum Configuration

For basic functionality, configure at least:
1. **One LLM provider** (OpenAI, Groq, or Gemini)
2. **Reddit API** (for question discovery)
3. **Sentry** (optional, for error tracking)

## Next Steps

1. Review `env.example` to see all available keys
2. Create `.env` file with your API keys
3. Install dependencies: `pip install -r requirements.txt`
4. Run the application and check which services are available

## Security Notes

- ⚠️ **Never commit `.env` file to git** (should be in `.gitignore`)
- ⚠️ API keys are sensitive - keep them secure
- ⚠️ Use environment variables in production, not hardcoded values
- ✅ The codebase handles missing API keys gracefully (features are disabled if keys are missing)

