"""Settings for the whole app, in one place.

Values come from the .env file (or real environment variables in production),
so you can change them without touching the code.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project folder. Real environment variables win over .env.
load_dotenv(Path(__file__).parent.parent / ".env")

# Which Gemini model every agent uses.
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# The file where conversations (sessions) are saved.
SESSIONS_DB = os.getenv("SESSIONS_DB", "sessions.db")
