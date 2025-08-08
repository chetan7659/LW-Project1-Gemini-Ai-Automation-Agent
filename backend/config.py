import os
import platform
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Gemini key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    # Not fatal — code will fall back to rule-based classification.
    print("⚠️  GEMINI_API_KEY not set in .env — LLM calls will be skipped or failover to local rules.")

# configure gemini if key present
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Expose genai (may be configured or not)
GENAI = genai

# Allowed commands: auto-detect if ALLOWED_SHELL_COMMANDS == "auto"
cfg_allowed = os.getenv("ALLOWED_SHELL_COMMANDS", "auto").strip().lower()
if cfg_allowed == "auto":
    if platform.system().lower() == "windows":
        ALLOWED_SHELL_COMMANDS = ["dir", "type", "echo", "systeminfo", "tasklist"]
    else:
        ALLOWED_SHELL_COMMANDS = ["df", "ls", "cat", "echo", "uptime"]
else:
    ALLOWED_SHELL_COMMANDS = [c.strip() for c in cfg_allowed.split(",") if c.strip()]

# SMTP settings (optional)
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
