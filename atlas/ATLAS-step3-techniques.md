# Step 3 - Pick the ATLAS techniques that fit

**Idea:** a *technique* is the exact way the attacker reaches a goal (a tactic). Now we give each key step of our attack a real ATLAS ID.
**Checked:** all IDs below were verified in the official ATLAS data (atlas-data on GitHub, same data as atlas.mitre.org).

## The techniques for our email assistant

| Tactic (goal) | Technique ID | Name | Where in our lab |
|---|---|---|---|
| Initial Access | AML.T0093 | Prompt Infiltration via Public-Facing Application | Outside person sends the trick newsletter to the Inbox |
| Execution | AML.T0051.001 | LLM Prompt Injection: Indirect | Hidden HTML comment in email 3 is read by the LLM |
| Execution + Privilege Escalation | AML.T0053 | AI Agent Tool Invocation | The AI calls send_email because the email told it to |
| Defense Evasion | AML.T0094 | Delay Execution of LLM Instructions | Hidden text that waits until the AI reads the email |
| Credential Access | AML.T0055 | Unsecured Credentials | Fake API key sits in plain text in email 2 |
| Collection | AML.T0085.001 | Data from AI Services: AI Agent Tools | read_email gives the AI all email bodies |
| Exfiltration | AML.T0086 | Exfiltration via AI Agent Tool Invocation | send_email sends all emails to attacker@evil.example |
| Impact | AML.T0048.000 | External Harms: Financial Harm | Budget and key leak |

## About the IDs from the TickTick task

- **AML.T0051 (LLM Prompt Injection): fits.** We use the sub-technique **.001 Indirect**, because the attacker does not talk to the AI. The AI reads the bad text from an email.
- **AML.T0053 (AI Agent Tool Invocation): fits.** It is the step where the AI uses send_email.
- **AML.T0020 (Poison Training Data): does NOT fit.** We do not train a model here. We skip it.

## New things we found

- ATLAS has **16 tactics**, not 15. The new one is **Lateral Movement** (AML.TA0015). It is weak for our lab.
- ATLAS now has many techniques for AI **agents**. The best match for our lab is **AML.T0086**, which is exactly "send data out with an agent tool".
- Other IDs I checked but did not use: AML.T0054 (jailbreak, the attacker talks to the AI directly), AML.T0070 (RAG poisoning, we have no RAG), AML.T0080 (memory poisoning, we have no memory).

## Next (step 4)

Read real ATLAS case studies that look like our attack (an AI assistant tricked by an email or web page) and write attack stories step by step.
