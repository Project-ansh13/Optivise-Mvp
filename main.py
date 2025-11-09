# main.py
import os
from app import app

import routes   # registers your existing routes
import health   # registers /health

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
