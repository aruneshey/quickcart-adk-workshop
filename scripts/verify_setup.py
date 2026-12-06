"""Step 00 — check that your machine is ready for the workshop.

Run from the repo root, with the virtual environment activated:
    python scripts/verify_setup.py
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OK, FAIL = "✅", "❌"
problems: int = 0  # how many checks failed


def check(label: str, passed: bool, hint: str = "") -> bool:
    global problems
    print(f"{OK if passed else FAIL} {label}")
    if not passed:
        problems += 1
        if hint:
            print(f"   -> {hint}")
    return passed


# 1. Python version
check(
    f"Python {sys.version.split()[0]} (need 3.10+)",
    sys.version_info >= (3, 10),
    "Install Python 3.10 or newer from https://www.python.org/downloads/",
)

# 2. ADK installed
try:
    import google.adk

    check(f"google-adk {google.adk.__version__} installed", True)
except ImportError:
    check("google-adk installed", False, "Activate .venv, then run `pip install -r requirements.txt`.")

# 3. .env file and API key
env_file = ROOT / ".env"
if check(".env file exists", env_file.exists(), "Run `cp .env.example .env` and add your key."):
    from dotenv import load_dotenv

    load_dotenv(env_file)

key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
key_ok = check(
    "GOOGLE_API_KEY is set",
    bool(key) and key != "paste-your-key-here",
    "Get a key at https://aistudio.google.com/apikey and put it in .env.",
)

# The same model our agents use.
model = "gemini-3.8-flash"

# 4. One real call to Gemini
if key_ok:
    try:
        from google import genai

        client = genai.Client()  # keep a reference so it isn't closed mid-call
        reply = client.models.generate_content(
            model=model, contents="Reply with exactly: ready"
        )
        check(f"Gemini answered using {model}: {(reply.text or '').strip()!r}", True)
    except Exception as e:  # show the reason, not a stack trace
        check(
            f"Gemini call with {model}",
            False,
            f"{type(e).__name__}: {e}. Check the key in .env.",
        )

print()
if problems:
    print(f"{problems} problem(s) found. Fix them and run this again.")
    sys.exit(1)
print("All set! Continue with: git checkout step-01-simple-agent")
