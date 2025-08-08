"""
api_executor.py
- If user_input contains a URL, perform a GET and return status + snippet.
- Otherwise return a mock message describing what we'd call.
"""

import re
import requests

URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)

def run_api_request(user_input: str) -> str:
    # Try to find a URL in the input
    m = URL_RE.search(user_input)
    if m:
        url = m.group(0)
        try:
            r = requests.get(url, timeout=8)
            text = r.text[:1000]  # limit output
            return f"🔗 GET {url} -> {r.status_code}\n\n{text}"
        except Exception as e:
            return f"❌ API request failed: {e}"
    # No URL found — return a helpful mock message
    return f"📡 (Mock) Would call API based on: '{user_input}'. Provide a full URL to perform a real GET."
