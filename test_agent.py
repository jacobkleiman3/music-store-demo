#!/usr/bin/env python3
"""Test script to verify the music store agent works locally."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agent import agent
from src.tools import CustomerContext
from src.config import AGENT_VERSION, get_langsmith_project

print(f"\n[Test Agent] Using {AGENT_VERSION} version")
print(f"[Test Agent] LangSmith project: {get_langsmith_project()}\n")

def test_music_search():
    """Test the music search capability."""
    print("\n" + "="*60)
    print("TEST 1: Music Search")
    print("="*60)

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "What rock albums do you have?"}]},
        config={"configurable": {"thread_id": "test-1"}},
        context=CustomerContext(customer_id=1),
    )

    # Print the assistant's response
    for msg in result["messages"]:
        if msg.type == "ai" and msg.content:
            print(f"\nAssistant: {msg.content}")


def test_purchase_history():
    """Test the purchase history capability."""
    print("\n" + "="*60)
    print("TEST 2: Purchase History (Customer 1)")
    print("="*60)

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Show me my recent purchases"}]},
        config={"configurable": {"thread_id": "test-2"}},
        context=CustomerContext(customer_id=1),
    )

    for msg in result["messages"]:
        if msg.type == "ai" and msg.content:
            print(f"\nAssistant: {msg.content}")


def test_invoice_details():
    """Test getting invoice details."""
    print("\n" + "="*60)
    print("TEST 3: Invoice Details")
    print("="*60)

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Tell me about invoice #98"}]},
        config={"configurable": {"thread_id": "test-3"}},
        context=CustomerContext(customer_id=1),
    )

    for msg in result["messages"]:
        if msg.type == "ai" and msg.content:
            print(f"\nAssistant: {msg.content}")


def interactive_chat(customer_id: int = 1):
    """Run an interactive chat session."""
    from src import db
    customer = db.get_customer_info(customer_id)

    print("\n" + "="*60)
    print("INTERACTIVE CHAT")
    if customer:
        print(f"Customer ID: {customer_id} ({customer['FirstName']} {customer['LastName']} from {customer['Country']})")
    else:
        print(f"Customer ID: {customer_id} (not found)")
    print("Type 'quit' to exit")
    print("="*60)

    thread_id = f"interactive-session-{customer_id}"
    messages = []

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ('quit', 'exit', 'q'):
            print("Goodbye!")
            break

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            result = agent.invoke(
                {"messages": messages},
                config={"configurable": {"thread_id": thread_id}},
                context=CustomerContext(customer_id=customer_id),
            )

            # Get the last AI message
            for msg in reversed(result["messages"]):
                if msg.type == "ai" and msg.content:
                    print(f"\nAssistant: {msg.content}")
                    messages.append({"role": "assistant", "content": msg.content})
                    break

        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "chat":
        # Check for customer_id as argument, otherwise prompt
        if len(sys.argv) > 2:
            customer_id = int(sys.argv[2])
        else:
            print("\nSample customers:")
            print("  1 - Luís Gonçalves (Brazil)")
            print("  2 - Leonie Köhler (Germany)")
            print("  3 - François Tremblay (Canada)")
            print("  5 - František Wichterlová (Czech Republic)")
            try:
                customer_id = int(input("\nEnter customer ID [1]: ").strip() or "1")
            except ValueError:
                customer_id = 1
        interactive_chat(customer_id)
    else:
        print("Running automated tests...")
        test_music_search()
        test_purchase_history()
        test_invoice_details()
        print("\n" + "="*60)
        print("All tests complete!")
        print("\nRun 'python test_agent.py chat' for interactive mode")
        print("="*60)
