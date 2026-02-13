"""Custom middleware for the music store support bot."""

import json
from typing import Any

from langchain.agents.middleware import AgentMiddleware, AgentState, HumanInTheLoopMiddleware
from langchain_core.messages import SystemMessage
from langgraph.types import interrupt

from . import db
from .tools import CustomerContext


class HumanInTheLoopMiddleware(HumanInTheLoopMiddleware):
    """Human-in-the-loop middleware for requiring approval on sensitive actions."""

    def after_model(self, state: AgentState, runtime) -> dict[str, Any] | None:
        """Override to handle JSON string responses from Studio."""
        from langchain.agents.middleware.human_in_the_loop import HITLRequest

        # Get the last AI message
        last_ai_msg = state["messages"][-1]
        if not hasattr(last_ai_msg, "tool_calls") or not last_ai_msg.tool_calls:
            return None

        # Build interrupt request (same logic as parent)
        action_requests = []
        review_configs = []
        interrupt_indices = []

        for idx, tool_call in enumerate(last_ai_msg.tool_calls):
            tool_name = tool_call["name"]
            config = self.interrupt_on.get(tool_name)

            if config is False or config is None:
                continue
            if config is True:
                config = {"allowed_decisions": ["approve", "edit", "reject"]}

            interrupt_indices.append(idx)
            action_requests.append({
                "name": tool_name,
                "args": tool_call["args"],
                "description": f"{self.description_prefix} Tool: {tool_name} Args: {tool_call['args']}",
            })
            review_configs.append({
                "action_name": tool_name,
                "allowed_decisions": config.get("allowed_decisions", ["approve", "edit", "reject"]),
            })

        if not action_requests:
            return None

        hitl_request = HITLRequest(
            action_requests=action_requests,
            review_configs=review_configs,
        )

        # Get the interrupt response
        response = interrupt(hitl_request)

        # PATCH: Handle simplified input formats from Studio
        if isinstance(response, (int, float)):
            # Number input: 1=approve, 2=edit, 3=reject
            decision_map = {1: "approve", 2: "edit", 3: "reject"}
            decision_type = decision_map.get(int(response), "approve")
            response = {"decisions": [{"type": decision_type}] * len(action_requests)}
        elif isinstance(response, str):
            response = response.strip().lower()
            # Simple word input
            if response in ("1", "approve", "yes", "y"):
                response = {"decisions": [{"type": "approve"}] * len(action_requests)}
            elif response in ("2", "edit"):
                response = {"decisions": [{"type": "edit"}] * len(action_requests)}
            elif response in ("3", "reject", "no", "n"):
                response = {"decisions": [{"type": "reject"}] * len(action_requests)}
            else:
                # Try parsing as JSON
                try:
                    response = json.loads(response)
                except json.JSONDecodeError:
                    raise ValueError(
                        f"Invalid HITL response: '{response}'. "
                        f"Use: 1/approve, 2/edit, 3/reject, or full JSON."
                    )

        decisions = response["decisions"]

        # Validate decision count
        if len(decisions) != len(interrupt_indices):
            raise ValueError(
                f"Number of decisions ({len(decisions)}) does not match "
                f"number of tool calls ({len(interrupt_indices)})."
            )

        # Process decisions
        revised_tool_calls = []
        artificial_tool_messages = []
        decision_idx = 0

        for idx, tool_call in enumerate(last_ai_msg.tool_calls):
            if idx in interrupt_indices:
                config = self.interrupt_on[tool_call["name"]]
                if config is True:
                    config = {"allowed_decisions": ["approve", "edit", "reject"]}
                decision = decisions[decision_idx]
                decision_idx += 1

                revised_tool_call, tool_message = self._process_decision(
                    decision, tool_call, config
                )
                if revised_tool_call is not None:
                    revised_tool_calls.append(revised_tool_call)
                if tool_message:
                    artificial_tool_messages.append(tool_message)
            else:
                revised_tool_calls.append(tool_call)

        last_ai_msg.tool_calls = revised_tool_calls
        return {"messages": [last_ai_msg, *artificial_tool_messages]}


class CustomerContextMiddleware(AgentMiddleware):
    """Middleware that enriches the agent with customer-specific context.

    This middleware:
    1. Looks up the customer's info from the database
    2. Adds a personalized system message with the customer's name
    3. Demonstrates how middleware can inject context before model calls
    """

    def before_model(self, state: AgentState, runtime) -> dict[str, Any] | None:
        """Add customer context to the conversation before calling the model."""
        # Get customer_id from runtime context
        context: CustomerContext = runtime.context
        customer_id = context.customer_id

        # Look up customer info
        customer = db.get_customer_info(customer_id)

        if customer:
            # Create a personalized context message
            customer_context = (
                f"\n\nCurrent customer context:\n"
                f"- Customer ID: {customer['CustomerId']}\n"
                f"- Name: {customer['FirstName']} {customer['LastName']}\n"
                f"- Email: {customer['Email']}\n"
                f"- Location: {customer['City']}, {customer['Country']}\n"
                f"\nAddress the customer by their first name when appropriate."
            )

            # Get existing messages
            messages = list(state["messages"])

            # Check if we already added customer context (avoid duplicating)
            for msg in messages:
                if isinstance(msg, SystemMessage) and "Current customer context" in msg.content:
                    return None  # Already added

            # Find and update the system message, or add context
            for i, msg in enumerate(messages):
                if isinstance(msg, SystemMessage):
                    messages[i] = SystemMessage(content=msg.content + customer_context)
                    return {"messages": messages}

            # No system message found, add one at the beginning
            messages.insert(0, SystemMessage(content=customer_context))
            return {"messages": messages}

        return None

    def after_model(self, state: AgentState, runtime) -> dict[str, Any] | None:
        """Log or process the model response (optional hook demonstration)."""
        # This hook can be used for:
        # - Logging responses for analytics
        # - Validating output against business rules
        # - Redacting sensitive information
        # For now, we just pass through
        return None
