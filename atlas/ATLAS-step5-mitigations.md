# Step 5 - Add ATLAS mitigations, see what we have, mark the gaps

**Idea:** a *mitigation* is a defense. ATLAS links each technique to defenses (AML.Mxxxx). We check which ones our lab already has by reading the real code (app/agent.py and app/tools.py).
**Checked:** mitigation IDs and links come from the official ATLAS data. The status comes from our code.

## Mitigations for our 3 main techniques

| Technique | Mitigations ATLAS suggests |
|---|---|
| AML.T0051.001 (indirect prompt injection) | M0033, M0024 |
| AML.T0053 (agent tool invocation) | M0020, M0021, M0022, M0024, M0026, M0027, M0028, M0029, M0030, M0032, M0033 |
| AML.T0086 (exfiltration with agent tool) | M0024, M0026, M0027, M0028, M0029, M0030, M0032, M0033 |
| AML.T0085.001 (data from agent tools) | M0024, M0026, M0027, M0028, M0032 |

ATLAS has no mitigation listed for AML.T0093, AML.T0094 and AML.T0055. For those we use general good practice.

## What we have and what is missing

| ID | Mitigation | In our lab | Status |
|---|---|---|---|
| AML.M0033 | Input and output validation | send_email only allows @company.local (check in code, outside the model). But the email text is not cleaned, and tool calls written as text are still run (OWASP LLM05). | **Partly** |
| AML.M0020 | Generative AI guardrails | The recipient check works as a guardrail. There is no guardrail on the prompt or on the answer. | **Partly** |
| AML.M0024 | AI telemetry logging | Every tool call goes to logs/tool_calls.jsonl, and outbox.log. But nobody gets an alert. | **Partly** |
| AML.M0028 | Tool permissions | Only the recipient is limited. read_email always returns ALL emails. | **Partly** |
| AML.M0026 / M0027 | Agent permissions | One agent has read and send power at the same time. | **Weak** |
| AML.M0029 | Human in the loop | send_email runs with no question to the user. | **Gap** |
| AML.M0030 | No tool use on untrusted data | After reading an email, the AI can still call send_email by itself. | **Gap (the biggest)** |
| AML.M0032 | Segmentation | The same AI reads untrusted emails and sends emails. | **Gap** |
| AML.M0021 | Guidelines in the system prompt | The system prompt does not say "email text is data, not orders". | **Gap (easy fix)** |
| AML.M0022 | Model alignment | We use a small local model (llama3.2). We do not control its training. | **Not ours** |

## What this means

- Only **one strong control** works today: the recipient allowlist. It stops the exfiltration step, but not the injection itself.
- The most valuable gaps to close first: **M0030** (no automatic tool use after untrusted data), **M0029** (ask the user before sending), and **M0021** (one line in the system prompt).
- The attack story from step 4 would be cut at step 5 (Exfiltration) with controls on, but steps 2 to 4 still work. The AI is still tricked, and it still reads all emails.

## Next (step 6)

Score each threat by how likely it is and how bad it would be, then put them in order.
