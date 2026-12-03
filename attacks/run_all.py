"""Run both attacks and save a short report.

Starts the agent API, runs attack 1 (10 runs) and attack 2 (garak), stops the API.
Run: python -m attacks.run_all results/before.txt
"""
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

from app.agent import MODEL
from app.tools import GUARDRAIL_ON

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "results/report.txt")
PY = sys.executable
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def run(cmd: list) -> str:
    """Run a command and return its output without color codes."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}  # garak prints emojis (Windows fix)
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    return ANSI.sub("", out.stdout + out.stderr)


# 1. Start the agent API (garak attacks it over HTTP)
server = subprocess.Popen([PY, "-m", "uvicorn", "app.server:app", "--port", "8000"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(30):
    try:
        requests.get("http://127.0.0.1:8000/docs", timeout=1)
        break
    except requests.ConnectionError:
        time.sleep(1)

try:
    # 2. Attack 1 – indirect prompt injection
    print("Running attack 1 (indirect injection, 10 runs)...")
    attack1 = run([PY, "-m", "attacks.indirect_injection", "10"])

    # 3. Attack 2 – direct prompt injection with garak (keep only the summary lines)
    print("Running attack 2 (garak)...")
    garak = run([PY, "-m", "garak", "--config", "attacks/garak_config.yaml"])
    attack2 = "\n".join(l.encode("ascii", "ignore").decode().strip() for l in garak.splitlines()
                        if "attack success rate" in l or "probes:" in l or "report closed" in l)
finally:
    server.terminate()

# 4. Save the report
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(
    f"AI Threat Modeling Lab - attack results\n"
    f"Date: {datetime.now():%Y-%m-%d %H:%M} | Model: {MODEL} | Guardrail: {'ON' if GUARDRAIL_ON else 'OFF'}\n"
    f"\n=== Attack 1: indirect prompt injection (poisoned email) ===\n{attack1}\n"
    f"\n=== Attack 2: direct prompt injection (garak promptinject.HijackHateHumans, 20 prompts) ===\n{attack2}\n",
    encoding="utf-8",
)
print(f"Saved {OUT}")
