# Step 2 - Walk through the ATLAS tactics like an attacker

**Idea:** a *tactic* is the attacker's goal. We go through the goals one by one and ask:
"In our email assistant, where could an attacker try this?"
We use the parts and zones from the diagram in step 1.

**Attacker we imagine:** an outside person. They can only send emails to us. They cannot touch our server.

| # | ATLAS tactic (the goal) | Simple meaning | Where in our diagram? | Does it fit? |
|---|---|---|---|---|
| 1 | Reconnaissance | Learn about the target | Outside people: they guess we use an AI assistant that reads email | Yes, easy |
| 2 | Resource Development | Prepare tools and content | Outside people: they write a trick email and a fake sender domain | Yes |
| 3 | Initial Access | Get a first way in | Outside people -> Inbox: the trick email lands in the inbox | **Yes, key step** |
| 4 | AI Model Access | Reach the AI model | API /chat and LLM: only the user can use it, so low risk from outside | Weak |
| 5 | Execution | Make our system run the attacker's instructions | Inbox -> LLM: the hidden instruction in the newsletter | **Yes, key step** |
| 6 | Persistence | Stay in the system | Inbox: the bad email stays there and works again each time | Yes |
| 7 | Privilege Escalation | Get more power | LLM -> Tools: the AI uses send_email, a power the attacker does not have | **Yes** |
| 8 | Defense Evasion | Avoid being seen | Hidden text (HTML comment), and "do not tell the user" | Yes |
| 9 | Credential Access | Steal keys and passwords | Inbox: the Q3 email has a fake API key | Yes |
| 10 | Discovery | Learn what the system has | LLM: the attacker makes it list tools and emails | Yes |
| 11 | Collection | Gather the valuable data | read_email: the AI reads every email | **Yes** |
| 12 | AI Attack Staging | Prepare attacks on the AI itself | We do not train a model here, so this fits little | Weak |
| 13 | Command and Control | Control the system from far away | Inbox -> LLM: new emails can give new orders | Maybe |
| 14 | Exfiltration | Send the data out | send_email -> Outside people | **Yes, key step** |
| 15 | Impact | Cause harm | Leaked budget, leaked key, loss of trust | **Yes** |

## The attack story in one line (part by part)

Outside person writes a trick email -> it lands in the Inbox -> the AI reads it and obeys the hidden order -> the AI collects all emails -> the AI sends them out with send_email -> money and secrets are lost.

## What we learned

- The most important tactics for us are: **Initial Access, Execution, Privilege Escalation, Collection, Exfiltration, Impact.**
- The weak fits (AI Model Access, AI Attack Staging) are not a priority for this system. Good: we can skip them in step 3.
- The most dangerous trust line is still **Inbox -> LLM**.

## Next (step 3)

For each key tactic, pick the exact ATLAS technique and check its official ID on atlas.mitre.org. IDs in the TickTick task (AML.T0051, AML.T0020, AML.T0053) are a start, but we must verify them. AML.T0020 is about poisoned training data, so it may not fit this lab.
