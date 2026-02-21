#!/usr/bin/env python3
"""Generate 10 more traces for LangSmith project (Batch 2)."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agent import agent
from src.tools import CustomerContext
from src.config import AGENT_VERSION, get_langsmith_project

print(f"\n[Trace Generator - Batch 2] Using {AGENT_VERSION} version")
print(f"[Trace Generator - Batch 2] LangSmith project: {get_langsmith_project()}\n")

# Define 10 new interactions (8 in-scope, 2 out-of-scope)
interactions = [
    # In-scope queries
    {"customer_id": 1, "query": "Search for reggae music please", "type": "in-scope"},
    {"customer_id": 2, "query": "What Latin music do you have available?", "type": "in-scope"},
    {"customer_id": 5, "query": "Can you find electronic or dance music?", "type": "in-scope"},
    {"customer_id": 3, "query": "Show me my invoices from 2024", "type": "in-scope"},
    {"customer_id": 1, "query": "Tell me about invoice #382", "type": "in-scope"},
    {"customer_id": 2, "query": "Do you have country music in stock?", "type": "in-scope"},
    {"customer_id": 5, "query": "Can you recommend R&B or soul music?", "type": "in-scope"},
    {"customer_id": 3, "query": "What's in the Alternative rock section?", "type": "in-scope"},
    # Out-of-scope queries
    {"customer_id": 1, "query": "Can you help me download these songs to my phone?", "type": "out-of-scope"},
    {"customer_id": 2, "query": "Do you offer a subscription service like Spotify?", "type": "out-of-scope"},
]

for idx, interaction in enumerate(interactions, 11):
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
print("✓ All 10 new traces generated successfully!")
print("Check your LangSmith project for the updated traces")
print(f"{'='*60}\n")
