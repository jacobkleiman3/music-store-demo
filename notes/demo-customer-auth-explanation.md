# Explaining Customer ID Configuration in the Demo

## The Story to Tell

> "In a real production deployment, the `customer_id` would come from your authentication system - when a user logs into your app, their identity is passed to the agent automatically.
>
> For this demo, we're simulating that by manually setting the customer ID in the configuration. Think of it as: **the user has already logged in, and we're telling the agent who they are.**
>
> This is important because it shows how **the same agent code** can serve different customers while ensuring each customer only sees their own data."

## Visual Explanation

```
PRODUCTION:                           DEMO:
┌─────────────┐                      ┌─────────────┐
│   User      │                      │   Studio    │
│   Logs In   │                      │   Config    │
└──────┬──────┘                      └──────┬──────┘
       │                                    │
       ▼                                    ▼
┌──────────────┐                    ┌──────────────┐
│ Auth System  │                    │  Manual Set  │
│ (OAuth/JWT)  │                    │ customer_id  │
└──────┬───────┘                    └──────┬───────┘
       │                                    │
       └────────────┬───────────────────────┘
                    │
                    ▼
            ┌───────────────┐
            │    Agent      │
            │ context.      │
            │ customer_id   │
            └───────────────┘
```

## Demo Flow Suggestion

1. **Show it working for Customer 1**: "Show me my purchases" → sees Customer 1's invoices

2. **Change to Customer 5**: "Now let's switch users - in production this would be a different person logging in"

3. **Same query, different results**: "Show me my purchases" → sees Customer 5's completely different invoices

4. **Key takeaway**: "The agent code didn't change. The middleware automatically scopes all database queries to the authenticated customer. This is how you build multi-tenant AI applications securely."

## One-Liner for Q&A

If someone asks "how would this work in production?":

> "Your app's auth layer would inject the customer_id into the agent's context at runtime - same pattern as passing a user session to any backend service."

## Sample Customers for Demo

| ID | Name | Country |
|----|------|---------|
| 1 | Luís Gonçalves | Brazil |
| 2 | Leonie Köhler | Germany |
| 3 | François Tremblay | Canada |
| 5 | František Wichterlová | Czech Republic |

## How to Set Customer ID

### In LangSmith Studio
Look for **Configuration** panel in right sidebar. Set:
```json
{
  "customer_id": 1
}
```

### Local Testing
```bash
# Default customer (ID 1)
python test_agent.py chat

# Specific customer (ID 5)
python test_agent.py chat 5
```

## Technical Details (If Asked)

The `context_schema` parameter in `create_agent()` defines what runtime context the agent expects:

```python
@dataclass
class CustomerContext:
    customer_id: int

agent = create_agent(
    model="claude-sonnet-4-5-20250929",
    tools=[...],
    context_schema=CustomerContext,  # <-- Defines expected context
)

# At invocation time, context is passed in:
agent.invoke(
    {"messages": [...]},
    context=CustomerContext(customer_id=42),  # <-- Injected at runtime
)
```

Tools access this via `ToolRuntime`:

```python
@tool
def get_purchase_history(runtime: ToolRuntime[CustomerContext]) -> str:
    customer_id = runtime.context.customer_id  # <-- Available to all tools
    # Query only this customer's data
    return db.get_customer_invoices(customer_id)
```

This pattern ensures data isolation without any tool needing to handle auth logic directly.
