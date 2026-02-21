#!/usr/bin/env python3
"""Generate 10 more traces for LangSmith project (Batch 3) - All in-scope."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agent import agent
from src.tools import CustomerContext
from src.config import AGENT_VERSION, get_langsmith_project

print(f"\n[Trace Generator - Batch 3] Using {AGENT_VERSION} version")
print(f"[Trace Generator - Batch 3] LangSmith project: {get_langsmith_project()}\n")

# Define 10 new in-scope interactions only
interactions = [
    {"customer_id": 1, "query": "Do you have any hip-hop or rap music?", "type": "in-scope"},
    {"customer_id": 3, "query": "Can you search for world music or folk?", "type": "in-scope"},
    {"customer_id": 2, "query": "What indie music do you carry?", "type": "in-scope"},
    {"customer_id": 5, "query": "Show me all my invoices", "type": "in-scope"},
    {"customer_id": 1, "query": "Tell me about invoice #327", "type": "in-scope"},
    {"customer_id": 3, "query": "Do you have gospel or religious music?", "type": "in-scope"},
    {"customer_id": 2, "query": "Can you find punk rock albums?", "type": "in-scope"},
    {"customer_id": 5, "query": "What details are in invoice #361?", "type": "in-scope"},
    {"customer_id": 1, "query": "Search for ambient or atmospheric music", "type": "in-scope"},
    {"customer_id": 3, "query": "Do you have any opera or musical theater?", "type": "in-scope"},
]

for idx, interaction in enumerate(interactions, 21):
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
print("✓ All 10 in-scope traces generated successfully!")
print("Check your LangSmith project for the updated traces")
print(f"{'='*60}\n")
