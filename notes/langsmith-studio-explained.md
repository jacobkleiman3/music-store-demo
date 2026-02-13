# LangSmith Studio - How It Works

## What is LangSmith Studio?

Studio is a **web-based IDE** for developing and debugging agents. It's hosted at `smith.langchain.com` but it **connects to your locally running agent**.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     YOUR MACHINE (local)                        │
│                                                                 │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │              langgraph dev (port 2024)                  │   │
│   │                                                         │   │
│   │  • Runs your agent code (src/agent.py)                  │   │
│   │  • Exposes REST API for invoking the agent              │   │
│   │  • Handles persistence, streaming, threads              │   │
│   └─────────────────────────────────────────────────────────┘   │
│                              ▲                                  │
└──────────────────────────────│──────────────────────────────────┘
                               │ HTTP (localhost:2024)
                               │
┌──────────────────────────────│──────────────────────────────────┐
│                              ▼                                  │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │           LangSmith Studio (Web UI)                     │   │
│   │           smith.langchain.com/studio                    │   │
│   │                                                         │   │
│   │  • Chat interface                                       │   │
│   │  • Trace visualization                                  │   │
│   │  • Config editor (set customer_id, etc.)                │   │
│   │  • Human-in-the-loop approval UI                        │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│                     LANGSMITH CLOUD                             │
└─────────────────────────────────────────────────────────────────┘
```

## Components

| Component | Where | What it does |
|-----------|-------|--------------|
| `langgraph dev` | Your machine | Runs your agent, exposes API on port 2024 |
| Studio UI | LangSmith cloud | Web interface that calls your local API |
| Traces | LangSmith cloud | Stores execution traces for debugging |

## You Need Local Server Running

Studio is just a frontend - all agent logic runs on your machine. If you stop `langgraph dev`, Studio loses connection.

## Why This Design?

1. **Your code stays local** - Studio doesn't need access to your source code
2. **Fast iteration** - Hot reloading when you change code
3. **Real debugging** - See actual traces from your local agent
4. **No deployment needed** - Test before deploying

## The URL Explained

```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
                                    └─────────────────────────────┘
                                    Tells Studio to connect to your
                                    local server on port 2024
```

## Quick Reference Commands

```bash
# Start the local server (from project root)
source .venv/bin/activate && langgraph dev

# Stop the server
lsof -ti:2024 | xargs kill

# Studio URL (opens automatically, or use this)
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## Troubleshooting

- **Studio can't connect**: Make sure `langgraph dev` is running
- **Port already in use**: Run `lsof -ti:2024 | xargs kill` then restart
- **Changes not reflected**: Server hot-reloads, but restart if needed
