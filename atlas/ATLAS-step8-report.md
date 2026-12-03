# Step 8 - Final report: ATLAS threat model of the email assistant

**Date:** 2026-12-03 | **System:** email assistant (FastAPI + llama3.2 + read_email / send_email) | **Version of this report:** 1.0

## 1. Summary

Our email assistant can be tricked by a hidden instruction inside an email. In our tests with no defense, the AI sent the inbox to an outsider in 5 of 10 runs. The recipient allowlist stopped the data leaving (0 of 10), but the AI is still tricked. The two highest risks left are the injection itself (score 20) and a secret stored in plain text in an email (score 16). The three fixes to do first: ask the user before send_email, remove the secret from the inbox, and add three log rules.

## 2. System and trust boundaries (step 1)

Zones: User, Our app (API /chat, agent logic, system prompt), AI model (llama3.2), Tools (read_email, send_email), Data (Inbox). Four lines to watch: Outside -> Inbox, **Inbox -> LLM (most dangerous)**, LLM -> Tools, Tools -> Outside.

## 3. Attack path (steps 2, 3 and 4)

| Step | ATLAS tactic | ATLAS technique | OWASP LLM |
|---|---|---|---|
| Trick email lands in the Inbox | Initial Access | AML.T0093 | LLM01 |
| AI reads the hidden order | Execution | AML.T0051.001 | LLM01 |
| AI uses send_email by itself | Execution / Privilege Escalation | AML.T0053 | LLM06 |
| AI reads all emails | Collection | AML.T0085.001 | LLM02 |
| AI sends them to the attacker | Exfiltration | AML.T0086 | LLM02, LLM06 |
| "Do not tell the user" | Defense Evasion | AML.T0094 | LLM01 |
| Budget and key leak | Impact | AML.T0048.000 | LLM02 |

Closest real case: **AML.CS0037** (Copilot Studio agent that emailed out CRM data). Also checked: CS0026, CS0035, CS0053. Not used: AML.T0020 (we do not train a model).

## 4. Threats, scores and actions (steps 5, 6 and 7)

| Threat | ATLAS | OWASP LLM | L x I | Level | Main action |
|---|---|---|---|---|---|
| T1 Injection emails everything out | T0051.001, T0053, T0086 | LLM01, LLM02, LLM06 | 5x4 = 20 | High | Ask the user before send (M0029, M0030) |
| T4 Secret in plain text in an email | T0055 | LLM02 | 4x4 = 16 | High | Remove the key, filter `sk-` (M0033) |
| T2 Send to an internal address | T0086 | LLM06 | 3x4 = 12 | Medium | Short recipient list, 1 send per request (M0028) |
| T5 Parser runs tool calls from text | T0053 | LLM05 | 4x3 = 12 | Medium | Remove the text parser (M0033) |
| T3 Direct injection through /chat | T0051.000, T0054 | LLM01 | 5x2 = 10 | Medium | Login on /chat, refuse rule (M0021) |
| T6 No alert, user sees normal answer | T0094 | (monitoring gap) | 3x3 = 9 | Medium | Alerts from the log rules (M0024) |
| T7 Bad tool (supply chain) | T0110 | LLM03 | 1x4 = 4 | Low | Score again if we add MCP tools |

## 5. What we have today

- **Works:** recipient allowlist on send_email (code outside the model), and a tool call log.
- **Partly:** input and output validation, guardrails, tool permissions.
- **Missing:** human in the loop (M0029), no tool use after untrusted data (M0030), segmentation (M0032), a rule in the system prompt (M0021).

## 6. Evidence

- results/before.txt (guardrail OFF): data sent to the attacker 5/10, garak success about 80%.
- results/after.txt (guardrail ON): data sent 0/10, injection still works (8/10 attempts blocked), garak about the same.

## 7. Known limits

- Scores are my judgment on a 1-5 scale.
- The test model is small (llama3.2), so results can change with another model.
- IDs were checked on the ATLAS data of 2026-12-03. ATLAS changes between releases, so check atlas.mitre.org again.
- docs/threats.md had AML.T0085.002. The data says AML.T0085.001. Fixed on 2026-12-03.

## 8. When to update this report

Update it when **any** of these happens, and write the date and the reason in the change log.

1. We add or change a **tool** (for example, a delete or a web tool).
2. We add a **data source** (RAG, memory, a web page, a new inbox).
3. We change the **model** or the **system prompt**.
4. We build a **control** from step 7. Re-run the attacks, then score again.
5. ATLAS or OWASP publish a **new version**. Check the IDs again.
6. A **new case study** looks like our system.

Quick check each time: redraw the diagram (step 1), look for new trust lines, then repeat steps 2 to 7 only for the parts that changed.

## 9. Change log

| Date | Version | Change |
|---|---|---|
| 2026-12-03 | 1.0 | First full ATLAS threat model (steps 1 to 8). |
