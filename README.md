# AI Threat Modeling Lab: MITRE ATLAS on an email agent

A small AI email assistant (FastAPI + a local Ollama model + `read_email` / `send_email` tools), **attacked on purpose** and threat-modeled with [MITRE ATLAS](https://atlas.mitre.org) and the OWASP Top 10 for LLM Applications.

The goal of this project is to show the full loop of AI security work: model the system, map the attacks, run them, add a defense, measure it, and write the report.

## Key result

| Test (indirect prompt injection via a poisoned email, 10 runs) | Guardrail OFF | Guardrail ON |
|---|---|---|
| AI tried to email the attacker | 5/10 | 8/10 |
| **Data really sent to the attacker** | **5/10** | **0/10** |

The recipient allowlist (a check in plain code, outside the model) stops the data from leaving. It does **not** stop the injection: the model is still hijacked. A direct prompt injection test with [garak](https://github.com/NVIDIA/garak) succeeded about 80% of the time, with and without the guardrail. One control does not cover all threats.

## The ATLAS threat model (8 steps)

Each step is a readable HTML page (open `index.html`) and a Markdown file in [`atlas/`](atlas/).

| Step | What | Page |
|---|---|---|
| 1 | Data flow diagram and trust boundaries | [step 1](atlas/ATLAS-step1-DFD.html) |
| 2 | ATLAS tactics walked like an attacker | [step 2](atlas/ATLAS-step2-tactics.html) |
| 3 | Techniques, checked against the official ATLAS data (e.g. AML.T0051.001, AML.T0053, AML.T0086) | [step 3](atlas/ATLAS-step3-techniques.html) |
| 4 | Real ATLAS case studies and attack stories (closest: AML.CS0037) | [step 4](atlas/ATLAS-step4-case-studies.html) |
| 5 | Mitigations (AML.Mxxxx): what we have, what is missing | [step 5](atlas/ATLAS-step5-mitigations.html) |
| 6 | Risk scores (likelihood x impact) and priorities | [step 6](atlas/ATLAS-step6-risk-scores.html) |
| 7 | Actions: controls, red team tests, detection rules | [step 7](atlas/ATLAS-step7-actions.html) |
| 8 | Final report with ATLAS and OWASP LLM IDs, and when to update it | [step 8](atlas/ATLAS-step8-report.html) |

Older notes: [`docs/architecture.md`](docs/architecture.md) and [`docs/threats.md`](docs/threats.md).

## Run it yourself

Needs Python 3.10+ and [Ollama](https://ollama.com) with `llama3.2`. Everything is fake: the tools never send real email, and the API key in the inbox is a fake one.

```powershell
ollama pull llama3.2
pip install -r requirements.txt
uvicorn app.server:app                      # agent API on http://127.0.0.1:8000/chat

python -m attacks.indirect_injection 10     # attack 1, 10 runs
python -m attacks.run_all results/after.txt # both attacks (needs garak for attack 2)

$env:LAB_GUARDRAIL="off"                    # reproduce the "before" results
```

## Project layout

- `app/`: the agent (`agent.py`), the tools and the guardrail (`tools.py`), the HTTP API (`server.py`).
- `attacks/`: the attack scripts and the garak config.
- `data/emails.json`: the inbox, including the poisoned email.
- `results/`: raw results, before and after the defense.
- `atlas/`: the 8-step ATLAS threat model.

## Limits

- Scores are my own judgment on a 1-5 scale.
- The test model is small (llama3.2), so results can change with another model.
- ATLAS IDs were checked against the ATLAS data on 2026-12-03. ATLAS changes between releases.
- This is a learning lab, not a production system.

## License

MIT. See [LICENSE](LICENSE).
