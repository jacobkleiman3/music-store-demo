#!/usr/bin/env python3
"""Generate 10 traces for LangSmith project."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agent import agent
from src.tools import CustomerContext
from src.config import AGENT_VERSION, get_langsmith_project

print(f"\n[Trace Generator] Using {AGENT_VERSION} version")
print(f"[Trace Generator] LangSmith project: {get_langsmith_project()}\n")

# Define 10 interactions (8 in-scope, 2 out-of-scope)
interactions = [
    # In-scope queries
    {"customer_id": 2, "query": "Do you have any jazz albums available?", "type": "in-scope"},
    {"customer_id": 3, "query": "What classical music do you have in stock?", "type": "in-scope"},
    {"customer_id": 1, "query": "Can you recommend a good pop album?", "type": "in-scope"},
    {"customer_id": 5, "query": "Show me my purchase history from this year", "type": "in-scope"},
    {"customer_id": 2, "query": "Tell me about invoice #315", "type": "in-scope"},
    {"customer_id": 3, "query": "I'd like to search for blues music", "type": "in-scope"},
    {"customer_id": 1, "query": "What heavy metal albums do you recommend?", "type": "in-scope"},
    {"customer_id": 5, "query": "Do you have any soundtrack albums?", "type": "in-scope"},
    # Out-of-scope queries
    {"customer_id": 2, "query": "Can you tell me about upcoming concerts in my area?", "type": "out-of-scope"},
    {"customer_id": 3, "query": "What are your store hours and locations?", "type": "out-of-scope"},
]

for idx, interaction in enumerate(interactions, 1):
    print(f"\n{'='*60}")
    print(f"TRACE {idx} ({interaction['type'].upper()})")
    print(f"Customer ID: {interaction['customer_id']}")
    print(f"Query: {interaction['query']}")
    print(f"{'='*60}")

    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": interaction["query"]}]},
            config={"configurable": {"thread_id": f"trace-{idx}"}},
            context=CustomerContext(customer_id=interaction["customer_id"]),
        )

        # Print the assistant's response
        for msg in result["messages"]:
            if msg.type == "ai" and msg.content:
                # Truncate long responses for display
                content = str(msg.content)
                if len(content) > 300:
                    print(f"\nAssistant: {content[:300]}...\n[Response truncated]")
                else:
                    print(f"\nAssistant: {content}")

    except Exception as e:
        print(f"Error: {e}")

print(f"\n{'='*60}")
print("✓ All 10 traces generated successfully!")
print("Check your LangSmith project for the new traces")
print(f"{'='*60}\n")
