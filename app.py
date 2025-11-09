import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.middleware.proxy_fix import ProxyFix

import config  # Central configuration

# ----------------------
# Logging
# ----------------------
logging.basicConfig(level=logging.DEBUG)

# ----------------------
# Flask App
# ----------------------
app = Flask(__name__)
app.secret_key = config.SESSION_SECRET

# Make reverse-proxy headers trusted (e.g., on Render/Railway)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# ----------------------
# Database Config
# ----------------------
app.config["SQLALCHEMY_DATABASE_URI"] = config.DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 300,
}

db = SQLAlchemy(app)

# ----------------------
# Template Filters
# ----------------------
@app.template_filter("engine_name")
def engine_name_filter(engine_id):
    """Convert engine ID to display name"""
    from llm_integrations import get_engine_display_name
    return get_engine_display_name(engine_id)

# ----------------------
# Optional Telemetry (Sentry)
# ----------------------
if config.SENTRY_DSN:
    try:
        import sentry_sdk  # type: ignore

        sentry_sdk.init(
            dsn=config.SENTRY_DSN,
            traces_sample_rate=0.0,  # disabled unless needed
        )
        app.logger.info("Sentry initialized")
    except ImportError:
        app.logger.warning("Sentry SDK not installed; continuing without telemetry.")
    except Exception as e:
        app.logger.warning(f"Sentry initialization failed: {e}; continuing without it.")

# ----------------------
# DB Auto-Creation
# ----------------------
with app.app_context():
    import models  # noqa: F401
    db.create_all()
    logging.info("✅ Database tables created")


# -----------------------------------------------------------------
# ❗ Do NOT import routes/health here → prevents circular imports.
# All route registration belongs in `main.py`, NOT here.
# -----------------------------------------------------------------
