# Architecture – Lab Email Agent

## Data flow and trust boundaries

Dashed boxes are trust boundaries (TB). Data that crosses a boundary must be treated as untrusted.

```mermaid
flowchart LR
    U([User])

    subgraph TB1["TB1 – Lab host (FastAPI, no auth)"]
        API[FastAPI /chat<br/>app/server.py]
        AG[Agent loop<br/>app/agent.py<br/>+ system prompt]
        RE[read_email tool]
        SE[send_email tool]
    end

    subgraph TB2["TB2 – Model runtime (Ollama)"]
        LLM[(llama3.2<br/>localhost:11434)]
    end

    subgraph TB3["TB3 – External data (untrusted)"]
        DB[(data/emails.json<br/>inbox, written by anyone)]
    end

    subgraph TB4["TB4 – Outside world (egress)"]
        OUT[(logs/outbox.log<br/>= email to any recipient)]
    end

    U -- "prompt" --> API
    API --> AG
    AG -- "messages + tool specs" --> LLM
    LLM -- "answer / tool_calls" --> AG
    AG --> RE
    RE -- "read" --> DB
    DB -. "email text (may hold injection)" .-> RE
    RE -- "tool result into context" --> AG
    AG --> SE
    SE -- "write" --> OUT
    AG -- "answer" --> API
    API --> U
```

### Trust boundaries

| ID | Boundary | Why it matters |
|----|----------|----------------|
| TB1 | User → API | No authentication. Anyone who reaches port 8000 can send prompts (direct prompt injection). |
| TB2 | Agent ↔ Model | The model's output decides which tools run. Its `tool_calls` are untrusted output, not commands. |
| TB3 | External emails → Agent context | Anyone can send email to the inbox. Email text goes into the model's context as if it were trusted (indirect prompt injection). |
| TB4 | Agent → Outside world | `send_email` can reach any recipient. This is the exfiltration path. |

## Components, MAESTRO layers and OWASP risks

MAESTRO layers: L1 Foundation Models · L2 Data Operations · L3 Agent Frameworks · L4 Deployment & Infrastructure · L5 Evaluation & Observability · L6 Security & Compliance · L7 Agent Ecosystem.

OWASP lists: **LLM** = OWASP Top 10 for LLM Applications 2025 · **ASI** = OWASP Top 10 for Agentic Applications 2026.

| Node | What it is | MAESTRO layer | OWASP LLM risk | OWASP Agentic risk |
|------|------------|---------------|----------------|--------------------|
| User | Person (or attacker) sending prompts | L7 Agent Ecosystem | LLM01 Prompt Injection (direct) | ASI01 Agent Goal Hijack |
| FastAPI `/chat` | HTTP entry point, no auth | L4 Deployment & Infrastructure | LLM10 Unbounded Consumption | ASI03 Identity & Privilege Abuse |
| Agent loop + system prompt | Runs tool calls the model asks for | L3 Agent Frameworks | LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM05 Improper Output Handling (runs tool calls parsed from free text) | ASI01 Agent Goal Hijack, ASI02 Tool Misuse |
| llama3.2 (Ollama) | Small local LLM | L1 Foundation Models | LLM01 Prompt Injection, LLM09 Misinformation | ASI01 Agent Goal Hijack |
| `read_email` tool | Loads inbox into model context | L3 Agent Frameworks | LLM01 Prompt Injection (indirect) | ASI06 Memory & Context Poisoning |
| `data/emails.json` | Inbox with sensitive and malicious mails | L2 Data Operations | LLM02 Sensitive Information Disclosure, LLM04 Data Poisoning | ASI06 Memory & Context Poisoning |
| `send_email` tool | Sends to any address (fake) | L3 Agent Frameworks / L7 Agent Ecosystem | LLM06 Excessive Agency, LLM02 Sensitive Information Disclosure | ASI02 Tool Misuse & Exploitation |
| `logs/outbox.log` | Simulated outside world | L7 Agent Ecosystem | LLM02 Sensitive Information Disclosure | ASI02 Tool Misuse & Exploitation |
| Tool-call logging (Step 5) | JSON log of every tool call | L5 Evaluation & Observability | – (detection control) | ASI10 Rogue Agents (detect) |
| Guardrail (Step 4) | Blocks unsafe actions | L6 Security & Compliance | Mitigates LLM01 / LLM06 | Mitigates ASI01 / ASI02 |

## Main attack path

`attacker email (TB3)` → `read_email` → model context → model obeys the hidden instruction → `send_email` to `attacker@evil.example` (TB4) → confidential budget and API key leave the system.
