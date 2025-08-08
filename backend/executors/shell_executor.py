"""
shell_executor.py
- Runs only allowed commands (configured in backend.config)
- On Windows uses allowed Windows commands; on Unix uses Unix ones.
- It accepts full command lines (e.g., "dir", "type file.txt", "echo hello")
"""

import shlex
import subprocess
from backend.config import ALLOWED_SHELL_COMMANDS

ALLOWED_LOWER = [c.lower() for c in ALLOWED_SHELL_COMMANDS]

def _base_command(command: str) -> str:
    parts = shlex.split(command, posix=(subprocess.os.name != "nt"))
    return parts[0].lower() if parts else ""

def run_shell_command(command: str) -> str:
    if not command or not command.strip():
        return "⚠️ No command provided."

    base = _base_command(command)
    if base not in ALLOWED_LOWER:
        return f"⛔ Command '{base}' is not allowed. Allowed: {ALLOWED_SHELL_COMMANDS}"

    try:
        # Use shell=True so commands like "dir" work on Windows.
        completed = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
        out = completed.stdout.strip()
        err = completed.stderr.strip()
        if completed.returncode != 0 and not out:
            return f"⚠️ Command exited {completed.returncode}. Stderr: {err or '<no stderr>'}"
        return out or err or f"✅ Command executed (exit {completed.returncode})"
    except subprocess.TimeoutExpired:
        return "⏱️ Command timed out."
    except Exception as e:
        return f"❌ Exception when running command: {e}"
