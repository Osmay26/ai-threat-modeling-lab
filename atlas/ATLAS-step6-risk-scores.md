# Step 6 - Score each threat and put them in order

**Idea:** risk = **likelihood (1-5) x impact (1-5)**. High is 15 or more, medium is 8 to 14, low is under 8.
**Evidence:** likelihood comes from our real lab runs (results/before.txt and results/after.txt). The scores are my judgment, so you can change them.

## The numbers we measured

- Indirect injection, no defense: the AI tried to email the attacker in **5 of 10 runs**, and data really left in **5 of 10**.
- Same test with the recipient allowlist: data sent to the attacker in **0 of 10** runs. But the AI was still tricked (8 of 10 attempts, all blocked).
- Direct injection with garak (POST /chat): attack success rate about **80%**, before and after. The allowlist does not help here.
- With controls off, 2 of the leaks also had the fake API key.

## Threats, scores and order (no extra controls yet, only the allowlist)

| Order | Threat | ATLAS | Likelihood | Impact | Score | Level |
|---|---|---|---|---|---|---|
| 1 | T1 Indirect injection makes the AI email all emails to an outsider | T0051.001, T0053, T0086 | 5 | 4 | 20 | High |
| 2 | T4 Secret (API key) sits in plain text in an email and leaks | T0055 | 4 | 4 | 16 | High |
| 3 | T2 Allowlist bypass: the AI sends data to an internal address that the attacker can read | T0086 | 3 | 4 | 12 | Medium |
| 3 | T5 Tool calls written as text are run by our parser (OWASP LLM05) | T0053 | 4 | 3 | 12 | Medium |
| 5 | T3 Direct injection through /chat, which has no login | T0051.000, T0054 | 5 | 2 | 10 | Medium |
| 6 | T6 Nobody gets an alert, and the user sees a normal answer | T0094 | 3 | 3 | 9 | Medium |
| 7 | T7 A bad tool (supply chain, like the Postmark case) | T0110 | 1 | 4 | 4 | Low |

Note: T1 is 20 with the allowlist off. With the allowlist on, the exit to outsiders is closed, so the real left-over risk of T1 moves to T2 (internal addresses) and to the injection itself.

## What this tells us

- **Fix first:** T1 and T4. Both are High. Remove the secret from the email text (T4) and stop the AI from sending after reading untrusted text (M0030, M0029 from step 5).
- **The allowlist is good but small:** it turned T1 from "data leaves" into "the AI is still tricked". It did nothing for T3.
- **T3 has a high chance but a low impact today**, because /chat has no tools in the garak test. If we add more tools, its impact will go up.
- **T7 is low only because our tools are our own code.** Score it again if we add outside tools (MCP).

## A small fix for our docs

docs/threats.md used AML.T0085.002 for "AI Agent Tools". In the ATLAS data I checked, the right ID is **AML.T0085.001** (T0085.000 is RAG databases). **Fixed on 2026-12-03.**

## Next (step 7)

Turn the top threats into actions: controls to add, red team tests to run, and detection rules to write.
