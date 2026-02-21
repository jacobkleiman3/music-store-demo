# Music Store Support Bot - Implementation Plan

## Overview

Build a customer support chatbot for a music store using LangChain's `create_agent` with middleware, connected to the Chinook SQLite database. Run in LangSmith Studio.

**Stack:** Python 3.11+, `uv` package manager

## Capabilities

| Capability | Tools | Description |
|------------|-------|-------------|
| **Music Search & Discovery** | `search_music` | Search tracks by artist, album, genre |
| **Purchase History** | `get_purchase_history`, `get_invoice_details` | View customer's orders and invoices |
| **Refund Requests** | `request_refund` | Request refund on a purchase (requires customer confirmation) |

## Middleware

| Middleware | Hook | Purpose |
|------------|------|---------|
| **CustomerContextMiddleware** | `before_model` | Reads `customer_id` from runtime context; adds personalized context to agent |
| **RefundConfirmationMiddleware** | `wrap_tool_call` | Interrupts for confirmation before executing `request_refund` |

### Customer Auth via Context (How it works)

```python
@dataclass
class CustomerContext:
    customer_id: int

agent = create_agent(
    model="claude-sonnet-4-5-20250929",
    tools=[...],
    middleware=[
        SummarizationMiddleware(...),
        RefundConfirmationMiddleware(),
        CustomerContextMiddleware(),
    ],
    context_schema=CustomerContext,
)

# Invoke with customer context (or set via LangSmith Studio UI)
agent.invoke(messages, context=CustomerContext(customer_id=42))
```

This allows demoing: "As Customer 1, I see X purchases. As Customer 5, I see different data."

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  create_agent                   │
├─────────────────────────────────────────────────┤
│  Middleware:                                    │
│    1. SummarizationMiddleware                   │
│    2. RefundConfirmationMiddleware              │
├─────────────────────────────────────────────────┤
│  Tools:                                         │
│    • search_music(query, genre?, artist?)       │
│    • get_purchase_history()                     │
│    • get_invoice_details(invoice_id)            │
│    • request_refund(invoice_id, reason)         │
├─────────────────────────────────────────────────┤
│  Model: claude-sonnet-4-5-20250929              │
└─────────────────────────────────────────────────┘
```

## Implementation Steps

### 1. Project Setup
- [ ] Initialize Python project with dependencies (`langchain`, `langsmith`, `sqlite3`)
- [ ] Download Chinook SQLite database
- [ ] Create `langgraph.json` for LangSmith Studio

**Files:** `pyproject.toml`, `langgraph.json`

### 2. Database Layer
- [ ] Create database connection utility
- [ ] Write helper functions for common queries (search tracks, get invoices, etc.)

**Files:** `src/db.py`

### 3. Tools
- [ ] `search_music(query, genre?, artist?)` - search tracks/albums/artists
- [ ] `get_purchase_history()` - get customer's invoices (uses customer_id from context)
- [ ] `get_invoice_details(invoice_id)` - get line items for an invoice
- [ ] `request_refund(invoice_id, reason)` - initiate refund request

**Files:** `src/tools.py`

### 4. Middleware
- [ ] `SummarizationMiddleware` - summarizes conversation history when it gets too long
- [ ] `RefundConfirmationMiddleware` - interrupts on `request_refund` tool calls for confirmation
- [ ] `CustomerContextMiddleware` - enriches agent with personalized customer context

**Files:** `src/middleware.py`

### 5. Agent
- [ ] Create agent with `create_agent()`
- [ ] Wire up tools and middleware
- [ ] Write system prompt

**Files:** `src/agent.py`

### 6. LangSmith Studio Integration
- [ ] Configure `langgraph.json` to point to agent
- [ ] Test in Studio

**Files:** `langgraph.json`

## File Structure

```
music-store-demo/
├── pyproject.toml
├── langgraph.json
├── Chinook.db
└── src/
    ├── __init__.py
    ├── db.py           # Database connection + queries
    ├── tools.py        # Tool definitions
    ├── middleware.py   # CustomerAuth + HumanInTheLoop
    └── agent.py        # Agent definition (entry point)
```

## Demo Flow (for presentation)

1. **Music Search**: "What rock albums do you have?" → shows catalog search
2. **Purchase History**: "Show me my recent purchases" → shows auth middleware scoping data
3. **Invoice Details**: "Tell me more about invoice #5" → deeper drill-down
4. **Refund Request**: "I'd like a refund on that order" → triggers customer confirmation interrupt
5. **LangSmith**: Show traces, middleware execution, debugging workflow

## Key Demo Points

- **Auth middleware**: Explain how customer_id flows through to all tools
- **Customer Confirmation**: Show the interrupt and confirmation flow in LangSmith Studio
- **Tracing**: Use LangSmith to show the full execution trace
- **Why LangSmith matters**: Debugging, observability, iteration
