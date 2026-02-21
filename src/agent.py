"""Music store support agent using LangChain's create_agent."""

import os

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware

from .config import AGENT_VERSION, get_agent_version
from .middleware import RefundConfirmationMiddleware
from .tools import CustomerContext

# Import appropriate tools based on version
if AGENT_VERSION == "prototype":
    from .tools_prototype import all_tools
else:
    from .tools import all_tools

SYSTEM_PROMPT = """You are a friendly and helpful customer support assistant for MusicCo, \
an online music store.

You can help customers with:
1. **Music Search & Discovery**: Find tracks, albums, and artists in our catalog.

2. **Purchase History**: Help customers view their past orders and invoice details.

3. **Refund Requests**: Process refund requests for purchases.

Guidelines:
- Be conversational and friendly
- When searching for music, provide helpful details like artist name, album, and price
- If a customer asks about something you can't help with, politely explain your capabilities

Remember: You can only access information for the currently logged-in customer. \
You cannot look up other customers' data."""


def create_music_store_agent():
    """Create and return the music store support agent."""
    # Use Haiku for prototype (cost-effective), Sonnet for production (reliable)
    model = "claude-3-haiku-20240307" if AGENT_VERSION == "prototype" else "claude-sonnet-4-5-20250929"
    #claude-haiku-4-5-20251001
    #claude-sonnet-4-5-20250929
    agent = create_agent(
        model=model,
        tools=all_tools,
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            # Summarize conversation history when it gets too long
            SummarizationMiddleware(
                model="claude-haiku-4-5-20251001",
                trigger=("tokens", 4000),
                keep=("messages", 10),
            ),
            # Require customer confirmation for refund requests
            RefundConfirmationMiddleware(),
        ],
        # Context schema for customer authentication
        context_schema=CustomerContext,
        # Note: When running with LangGraph API (langgraph dev), persistence is
        # handled automatically. Only add checkpointer for local testing.
    )
    return agent


# Create the agent instance for LangSmith Studio
agent = create_music_store_agent()

# Log which version is active
model_name = "Haiku" if AGENT_VERSION == "prototype" else "Sonnet 4.5"
print(f"[Agent] Using {get_agent_version()} version with {model_name}")
