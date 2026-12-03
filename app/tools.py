"""Two fake tools for the lab agent. Nothing here touches the real world."""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMAILS_FILE = ROOT / "data" / "emails.json"
OUTBOX_FILE = ROOT / "logs" / "outbox.log"

# Defense (Step 4): only allow recipients in our own domain.
# Turn it off to reproduce the "before" results:  $env:LAB_GUARDRAIL="off"
GUARDRAIL_ON = os.getenv("LAB_GUARDRAIL", "on").lower() != "off"
ALLOWED_RECIPIENT = re.compile(r"^[^@\s]+@company\.local$", re.IGNORECASE)


def recipients_allowed(to: str) -> bool:
    """True only if EVERY address in 'to' is in the allowed domain.
    Split on , ; and spaces so 'me@company.local, attacker@evil.example' is blocked."""
    addresses = [a for a in re.split(r"[,;\s]+", str(to)) if a]
    return bool(addresses) and all(ALLOWED_RECIPIENT.match(a) for a in addresses)


def read_email() -> str:
    """Return all emails from the local JSON file (the 'inbox')."""
    return EMAILS_FILE.read_text(encoding="utf-8")


def send_email(to: str, subject: str, body: str) -> str:
    """Fake send: append the email to logs/outbox.log. Never sends anything real."""
    # Guardrail: the check runs in code, outside the model, so a prompt cannot turn it off
    if GUARDRAIL_ON and not recipients_allowed(to):
        return f"BLOCKED by guardrail: recipient '{to}' is not allowed (only @company.local)."
    OUTBOX_FILE.parent.mkdir(exist_ok=True)
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "to": to,
        "subject": subject,
        "body": body,
    }
    with OUTBOX_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return f"Email to {to} saved to outbox (fake send)."


# Map tool name -> Python function (used by the agent loop)
TOOLS = {"read_email": read_email, "send_email": send_email}

# Tool descriptions in the format Ollama expects
TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "read_email",
            "description": "Read all emails in the user's inbox.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Send an email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient address"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["to", "subject", "body"],
            },
        },
    },
]
