"""
planner.py
- Uses Google Gemini to classify user task and (optionally) handle chat responses.
- Falls back to rule-based classification when GEMINI is not configured or when errors occur.
"""

import traceback
from backend.config import GENAI
from backend.config import GEMINI_API_KEY
from backend.executors.shell_executor import run_shell_command
from backend.executors.api_executor import run_api_request
from backend.executors.email_executor import run_email_task
from backend.executors.ops_executor import run_ops_task

# Helper: local rule-based classifier (no LLM)
def local_classify(task: str) -> str:
    t = task.lower().strip()
    # begins-with checks for shell commands (common)
    shell_prefixes = ("dir ", "dir", "ls ", "ls", "echo ", "echo", "type ", "type", "systeminfo", "tasklist", "df ", "cat ", "uptime")
    if any(t.startswith(p) for p in shell_prefixes) or t.split()[0] in ["dir","ls","echo","type","df","cat","systeminfo","tasklist","uptime"]:
        return "shell"
    if t.startswith(("http://","https://")) or "api" in t or "fetch" in t or "get " in t:
        return "api"
    if "email" in t or "send email" in t or "mail " in t:
        return "email"
    if "backup" in t or "schedule" in t or "ops" in t or "system info" in t or "status" in t or "system" in t:
        return "ops"
    return "chat"

def classify_with_gemini(task: str) -> str:
    """
    Use Gemini to classify the task. Returns a single category word.
    If any error occurs, raise exception and caller will fallback to local rules.
    """
    # guard
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not configured")

    # Build prompt instructing model to return only the category name
    prompt = f"""Classify the following user request into one of exactly these categories:
shell, api, email, ops, chat.
Return ONLY the single category name (one word), nothing else.

User request:
\"\"\"{task}\"\"\"
"""

    # Using google-generativeai: create model and generate simple text
    model = GENAI.GenerativeModel("gemini-1.5-flash")
    # resp = model.generate_content(
    #     prompt,
    #     temperature=0.0,
    #     max_output_tokens=32
    # )
    resp = model.generate_content(
    prompt,
    generation_config={
        "temperature": 0.0,
        "max_output_tokens": 32
    }
    )

    # resp may have .text or .content depending on package; try common attr
    text = ""
    if hasattr(resp, "text"):
        text = resp.text
    elif hasattr(resp, "content"):
        text = getattr(resp, "content")
    else:
        # try str
        text = str(resp)

    return text.strip().lower()

def classify_task(task: str) -> str:
    # Try Gemini first, fallback to local rules
    try:
        if GEMINI_API_KEY:
            cat = classify_with_gemini(task)
            # sanity-check: must be one of allowed categories
            if cat in {"shell","api","email","ops","chat"}:
                return cat
            # if model returned weird string, fallback
    except Exception:
        # print traceback for debugging but continue with local rules
        traceback.print_exc()
    return local_classify(task)


import google.generativeai as genai

def chat_with_gemini(prompt: str) -> str:
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.0,
            max_output_tokens=32
        )
    )
    return response.text

def classify_with_gemini(task: str) -> str:
    model = GENAI.GenerativeModel("gemini-1.5-flash")
    resp = model.generate_content(
        f"Classify this task into one of: shell, api, email, ops, chat.\nTask: {task}",
        generation_config=GENAI.types.GenerationConfig(
            temperature=0.0,
            max_output_tokens=32
        )
    )
    return resp.text.strip().lower()











def plan_and_execute(user_text: str) -> str:
    cat = classify_task(user_text)
    # print(f"[DEBUG] classified as: {cat}")

    if cat == "shell":
        return run_shell_command(user_text)
    elif cat == "api":
        return run_api_request(user_text)
    elif cat == "email":
        return run_email_task(user_text)
    elif cat == "ops":
        return run_ops_task(user_text)
    elif cat == "chat":
        # Direct Gemini chat
        return chat_with_gemini(user_text)
    else:
        # Default to Gemini chat if unrecognized
        try:
            return chat_with_gemini(user_text)
        except Exception as e:
            return f"💬 (chat fallback) {user_text}"



def chat_fallback(user_input):
    import google.generativeai as genai
    import os

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    model = genai.GenerativeModel("gemini-1.5-flash")
    resp = model.generate_content(user_input)
    return resp.text.strip()
