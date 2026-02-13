"""Music store support agent using LangChain's create_agent."""

import os

from langchain.agents import create_agent

from .middleware import HumanInTheLoopMiddleware
from .tools import CustomerContext, all_tools

SYSTEM_PROMPT = """You are a friendly and helpful customer support assistant for Melodify, \
an online music store.

You can help customers with:
1. **Music Search & Discovery**: Find tracks, albums, and artists in our catalog. \
   You can search by name, filter by genre (Rock, Jazz, Classical, etc.), or find music by artist.

2. **Purchase History**: Help customers view their past orders and invoice details.

3. **Refund Requests**: Process refund requests for purchases. Note that refund requests \
   require manager approval.

Guidelines:
- Be conversational and friendly
- When searching for music, provide helpful details like artist name, album, and price
- Always confirm important actions before proceeding
- If a customer asks about something you can't help with, politely explain your capabilities

Remember: You can only access information for the currently logged-in customer. \
You cannot look up other customers' data."""


def create_music_store_agent():
    """Create and return the music store support agent."""
    agent = create_agent(
        model="claude-sonnet-4-5-20250929",
        tools=all_tools,
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            # Require human approval for refund requests
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "request_refund": {
                        "allowed_decisions": ["approve", "edit", "reject"],
                    },
                    # Other tools don't require approval
                    "search_music": False,
                    "get_purchase_history": False,
                    "get_invoice_details": False,
                },
                description_prefix="Refund request pending approval",
            ),
        ],
        # Context schema for customer authentication
        context_schema=CustomerContext,
        # Note: When running with LangGraph API (langgraph dev), persistence is
        # handled automatically. Only add checkpointer for local testing.
    )
    return agent


# Create the agent instance for LangSmith Studio
agent = create_music_store_agent()
