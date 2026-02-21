# Music Store Demo

## Task

Help build a simple customer support chatbot demo for a music store using LangChain OSS and LangSmith.

## Overview

This repo contains a customer support chatbot demo for a music store, built using LangChain OSS and LangSmith. The bot uses the Chinook dataset (a sample music store database) and demonstrates agent capabilities for tasks like music recommendations and customer transaction handling.

For full demo requirements, architecture considerations, and presentation guidelines, see [notes/demo-instructions.md](./notes/demo-instructions.md).

## Project Structure

```
music-store-demo/
├── src/
│   ├── agent.py        # Main agent using create_agent()
│   ├── tools.py        # 4 tools + CustomerContext schema
│   ├── db.py           # SQLite database queries
│   └── middleware.py   # Custom middleware (not currently used)
├── notes/
│   ├── demo-instructions.md          # Original task requirements
│   ├── demo-plan.md                  # Implementation plan
│   ├── langsmith-studio-explained.md # How Studio architecture works
│   ├── demo-customer-auth-explanation.md # How to explain auth in demo
│   └── slides-info.md                # Slide deck overview and presentation flow
├── slides/                           # Presentation slides (PNG images)
├── Chinook.db          # SQLite music store database
├── langgraph.json      # LangSmith Studio configuration
├── pyproject.toml      # Python dependencies
├── test_agent.py       # Local testing script
├── evals.py            # LangSmith evaluations demo
└── .venv/              # Python 3.12 virtual environment
```

## Agent Capabilities

| Capability | Tool | Description |
|------------|------|-------------|
| Music Search | `search_music` | Search tracks/albums by name, genre, artist |
| Purchase History | `get_purchase_history` | View customer's invoices |
| Invoice Details | `get_invoice_details` | Get line items for an invoice |
| Refund Requests | `request_refund` | Request refund (requires customer confirmation) |

## Middleware

- **HumanInTheLoopMiddleware**: Requires customer confirmation before executing `request_refund`

## Customer Context

The agent uses `context_schema=CustomerContext` to receive the authenticated customer's ID at runtime. Tools access this via `ToolRuntime[CustomerContext]` to scope queries to that customer only.

## Running the Project

### Prerequisites
- Python 3.12 (installed via homebrew at `/opt/homebrew/bin/python3.12`)
- Virtual environment at `.venv/`

### Local Testing
```bash
# Activate virtual environment
source .venv/bin/activate

# Run automated tests
python test_agent.py

# Interactive chat (prompts for customer ID)
python test_agent.py chat

# Interactive chat with specific customer
python test_agent.py chat 5
```

### LangSmith Studio
```bash
# Activate virtual environment
source .venv/bin/activate

# Start the local server
langgraph dev

# Studio URL (opens automatically)
# https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024

# Stop the server
lsof -ti:2024 | xargs kill
```

### Running Evaluations
```bash
# Activate virtual environment
source .venv/bin/activate

# Run both evaluation experiments
python evals.py

# View results at https://smith.langchain.com
```

**Evaluations include:**
1. **Tool Call Accuracy** (`music-store-tool-calls` dataset) - Deterministic evaluator checking correct tool usage
2. **Response Quality** (`music-store-response-quality` dataset) - LLM-as-judge evaluator for correctness + helpfulness

## Sample Customers (for testing)

| ID | Name | Country |
|----|------|---------|
| 1 | Luís Gonçalves | Brazil |
| 2 | Leonie Köhler | Germany |
| 3 | François Tremblay | Canada |
| 5 | František Wichterlová | Czech Republic |

## Reference Documentation

All in the `notes/` folder:
- `demo-instructions.md` - Original task requirements
- `demo-plan.md` - Implementation plan
- `langsmith-studio-explained.md` - How Studio architecture works
- `demo-customer-auth-explanation.md` - How to explain customer auth in the demo
- `slides-info.md` - Slide deck overview and presentation flow

## Environment Variables

Required in `.env`:
- `ANTHROPIC_API_KEY` - For Claude model
- `LANGSMITH_API_KEY` - For tracing
- `LANGSMITH_TRACING=true`
- `LANGSMITH_PROJECT=customer-support-agent`
