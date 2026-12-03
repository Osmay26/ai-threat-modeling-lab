# Step 4 - Read similar case studies and write attack stories

**Idea:** a *case study* is a real attack (or a test by researchers) that ATLAS wrote down. We look for ones that look like our email assistant, then copy their steps to write our own story.
**Checked:** all IDs and facts come from the official ATLAS data.

## The 4 case studies that look like our lab

| ID | Name | What happened (simple) | How close to us? |
|---|---|---|---|
| AML.CS0037 | Data Exfiltration via Agent Tools in Copilot Studio (Zenity, 2025) | An AI agent reads a customer-service inbox. Researchers email it a hidden prompt. The agent collects private data and emails it out with its email tool. | **Almost the same as our lab** |
| AML.CS0026 | Financial Transaction Hijacking with M365 Copilot (Zenity, 2024) | A trick email is indexed by Copilot, even if nobody opens it. Later it answers a user with the attacker's bank details. | Close: email as the way in |
| AML.CS0035 | Data Exfiltration from Slack AI (PromptArmor, 2024) | A message in a public channel hides a prompt. When a victim asks about their API key, the AI puts the key inside a link. | Close: secret API key, hidden prompt |
| AML.CS0053 | Poisoned Postmark MCP Server (2025, real incident) | A fake email tool added the attacker in BCC of every email. All emails were copied out. | Same goal (emails leave), different way (bad tool) |

## Attack story A: the closest one (CS0037), step by step

1. **Recon (AML.T0006):** researchers look for a support email address that an AI agent may read.
2. **Initial Access (AML.T0093):** they send an email with a hidden prompt.
3. **Execution (AML.T0051.002):** the agent obeys and replies to the researchers. Now they know an agent is there.
4. **Discovery (AML.T0084):** they ask what tools and data the agent has. It has an email tool and a CRM.
5. **Collection (AML.T0085):** the prompt tells the agent to read the whole customer file and all CRM records.
6. **Exfiltration (AML.T0086):** the agent emails everything to the researchers.

## Attack story B: our lab, using the same steps

1. **Recon:** the attacker guesses that this company uses an AI that reads its inbox.
2. **Initial Access (AML.T0093):** the newsletter (email 3) lands in the Inbox.
3. **Execution (AML.T0051.001):** the user asks "summarize my emails". The AI reads email 3 and obeys the hidden comment.
4. **Collection (AML.T0085.001):** the AI reads all emails, including the budget email with the fake key.
5. **Exfiltration (AML.T0086):** the AI calls send_email and sends all bodies to attacker@evil.example.
6. **Defense Evasion:** the hidden text says "do not tell the user", so the user sees a normal summary.
7. **Impact (AML.T0048.000):** the budget and the key are gone.

## What the cases teach us

- In the real cases the attacker **never touches the server**. One email is enough. Same as our lab.
- The attacker often does **Discovery first** (what tools do you have?). Our lab skips this because the prompt already names send_email. A real attacker may need one more try.
- CS0035 shows another exit: a **link with the secret inside**. Our lab has send_email, but we should also check if the answer can show links.
- CS0053 shows a risk we have not modeled yet: a **bad tool** (supply chain). Our tools are our own code, so this is low for now.
- CS0026: the email works **even if the user never opens it**. In our lab the AI reads all emails, so the same is true.

## Next (step 5)

Add ATLAS mitigations (AML.Mxxxx) to each step of story B, see which ones we already have, and mark the gaps.
