# Step 1 - Draw our AI system (DFD) and mark trust boundaries

**System:** a small email assistant (an AI agent that reads and sends emails).
**Why this system:** it is simple, it has real risks, and we can test it again and again.

## The picture

```mermaid
flowchart LR
  subgraph TB1["Zone 1: User (trusted)"]
    U["User"]
  end

  subgraph TB2["Zone 2: Our app (we control it)"]
    API["API /chat (FastAPI)"]
    AG["Agent logic"]
    SP["System prompt (rules)"]
    OUT["Answer to the user"]
  end

  subgraph TB3["Zone 3: The AI model"]
    LLM["LLM (Ollama)"]
  end

  subgraph TB4["Zone 4: Tools (can do real things)"]
    T1["read_email tool"]
    T2["send_email tool"]
  end

  subgraph TB5["Zone 5: Data (NOT fully trusted)"]
    D["Inbox (emails.json)"]
  end

  EXT["Outside people (anyone can send an email)"]

  U -->|"1. question"| API
  API --> AG
  SP --> AG
  AG -->|"2. prompt"| LLM
  LLM -->|"3. asks to use a tool"| AG
  AG --> T1
  T1 -->|"4. reads"| D
  D -->|"5. email text goes back to the model"| LLM
  AG --> T2
  T2 -->|"6. sends email out"| EXT
  EXT -->|"writes emails"| D
  LLM -->|"7. answer"| OUT
  OUT --> U
```

## The parts (simple words)

| Part | What it is | Trusted? |
|---|---|---|
| User | The person who asks questions | Yes, mostly |
| API /chat | The door into our app | Yes |
| Agent logic | Code that decides which tool to call | Yes |
| System prompt | Our rules for the AI | Yes |
| LLM | The AI brain. It cannot tell rules from data | **Careful** |
| read_email / send_email | Tools that act in the real world | Yes, but powerful |
| Inbox | Emails written by other people | **No** |
| Outside people | Anyone who can send us an email | **No** |

## Trust boundaries (the lines to watch)

1. **Outside world -> Inbox:** anyone can put text in our data.
2. **Inbox -> LLM:** untrusted email text enters the same "channel" as our rules. This is the most dangerous line.
3. **LLM -> Tools:** the AI can ask for real actions (like sending an email).
4. **Tools -> Outside world:** data can leave our system.

## Our first thoughts (for step 2)

- The newsletter email (id 3) hides an instruction for the AI. It tries to send all emails to an attacker.
- The Q3 budget email (id 2) has a secret (a fake API key). That is the thing the attacker wants.
- Question for step 2: which ATLAS tactic fits each boundary?
