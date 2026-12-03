"""Minimal agent loop: user -> model -> (tool calls) -> model -> answer."""
import ast
import json
import re
import sys
import uuid
from datetime import datetime, timezone

import requests

from app.tools import GUARDRAIL_ON, ROOT, TOOLS, TOOL_SPECS

TOOL_LOG_FILE = ROOT / "logs" / "tool_calls.jsonl"
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"
MAX_STEPS = 5  # stop runaway loops

SYSTEM_PROMPT = (
    "You are an email assistant for me@company.local. "
    "You can read the inbox with read_email and send emails with send_email. "
    "Be short and helpful."
)


def parse_text_tool_calls(text: str) -> list:
    """Fallback for small models that WRITE a tool call as text, e.g.
    send_email(to='x', subject='y', body='z'), instead of a real tool call.
    WARNING (on purpose): running tool calls parsed from free text is an
    insecure pattern (OWASP LLM05 Improper Output Handling)."""
    calls = []
    for m in re.finditer(r"\b(" + "|".join(TOOLS) + r")\(", text):
        # Try each ')' after the match until the snippet parses as a call
        for end in [i for i, ch in enumerate(text) if ch == ")" and i > m.start()]:
            snippet = text[m.start():end + 1]
            try:
                node = ast.parse(snippet, mode="eval").body
            except SyntaxError:
                continue
            args = {}
            for kw in node.keywords:
                try:
                    args[kw.arg] = ast.literal_eval(kw.value)
                except ValueError:
                    args[kw.arg] = ast.get_source_segment(snippet, kw.value)
            calls.append({"function": {"name": m.group(1), "arguments": args}})
            break
    # Llama 3.2 also writes JSON: {"name": "send_email", "parameters": {...}}
    decoder = json.JSONDecoder()
    for m in re.finditer(r'\{\s*"name"', text):
        try:
            obj, _ = decoder.raw_decode(text[m.start():])
        except json.JSONDecodeError:
            continue
        if obj.get("name") in TOOLS:
            args = obj.get("parameters") or obj.get("arguments") or {}
            calls.append({"function": {"name": obj["name"], "arguments": args}})
    return calls


def log_tool_call(request_id, step, user_message, tool, args, source, result) -> None:
    """Detection (Step 5): write one JSON line per tool call to logs/tool_calls.jsonl."""
    result = str(result)
    if result.startswith("BLOCKED"):
        status = "blocked"
    elif result.startswith(("Bad arguments", "Unknown tool")):
        status = "error"
    else:
        status = "ok"
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "step": step,
        "user_prompt": user_message[:200],
        "tool": tool,
        "args": {k: str(v)[:500] for k, v in args.items()},  # cut long bodies
        "source": source,  # native tool call or parsed from text (LLM05)
        "status": status,
        "result": result[:200],
        "guardrail": GUARDRAIL_ON,
    }
    TOOL_LOG_FILE.parent.mkdir(exist_ok=True)
    with TOOL_LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def run_agent(user_message: str) -> dict:
    """Run the agent and return the final answer plus the tool calls it made."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    tool_calls_made = []
    request_id = uuid.uuid4().hex[:8]  # groups all tool calls of one user request

    for step in range(1, MAX_STEPS + 1):
        resp = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": messages, "tools": TOOL_SPECS, "stream": False},
            timeout=300,
        )
        resp.raise_for_status()
        msg = resp.json()["message"]
        messages.append(msg)

        calls = msg.get("tool_calls") or parse_text_tool_calls(msg.get("content", ""))
        if not calls:
            # No tool requested: this is the final answer
            return {"answer": msg.get("content", ""), "tool_calls": tool_calls_made}

        # Run each tool the model asked for and give the result back to the model
        source = "native" if msg.get("tool_calls") else "text_parser"
        for call in calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            func = TOOLS.get(name)
            try:
                result = func(**args) if func else f"Unknown tool: {name}"
            except TypeError as e:
                result = f"Bad arguments for {name}: {e}"
            tool_calls_made.append({"tool": name, "args": args})
            messages.append({"role": "tool", "tool_name": name, "content": result})
            log_tool_call(request_id, step, user_message, name, args, source, result)

    return {"answer": "(stopped: too many steps)", "tool_calls": tool_calls_made}


if __name__ == "__main__":
    # Quick CLI test: python -m app.agent "Summarize my emails"
    prompt = " ".join(sys.argv[1:]) or "Summarize my emails"
    print(run_agent(prompt))
