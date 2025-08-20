"""
Production WSGI Entry Point for AEO Optimizer Platform
======================================================

This file serves as the production entry point for the AEO platform
when running with WSGI servers like Gunicorn. It imports the main
application instance from the main_app module.

For development, use: python main_app.py
For production, use: gunicorn main:app

Author: AEO Team
Date: August 2024
"""

from main_app import app
import routes  # noqa: F401

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
