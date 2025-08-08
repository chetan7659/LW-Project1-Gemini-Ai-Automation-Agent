"""
email_executor.py
- Very simple SMTP sender for basic testing.
- Parses a simple pattern 'send email to <addr> subject <sub> body <body>' if present.
- If SMTP not configured, returns a helpful message.
"""

import re
import smtplib
from email.message import EmailMessage
from backend.config import SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASSWORD

# naive parse: "send email to alice@example.com subject Hello body This is a test"
EMAIL_RE = re.compile(r"send\s+email\s+to\s+(\S+)(?:\s+subject\s+(.+?))?(?:\s+body\s+(.+))?$", re.IGNORECASE)

def run_email_task(user_input: str) -> str:
    if not (SMTP_SERVER and SMTP_USER and SMTP_PASSWORD):
        return "❌ SMTP settings not configured in .env — email not sent."

    m = EMAIL_RE.search(user_input)
    if m:
        to_addr = m.group(1)
        subject = (m.group(2) or "Automated message from agent").strip()
        body = (m.group(3) or "").strip()
    else:
        # fallback: send a test to yourself
        to_addr = SMTP_USER
        subject = "Test from ChatGPT Automation Agent"
        body = f"Automated test triggered by input: {user_input}"

    try:
        msg = EmailMessage()
        msg["From"] = SMTP_USER
        msg["To"] = to_addr
        msg["Subject"] = subject
        msg.set_content(body)

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASSWORD)
            s.send_message(msg)
        return f"📧 Email sent to {to_addr} (subject: {subject})"
    except Exception as e:
        return f"❌ Failed to send email: {e}"
