"""Custom middleware for the music store support bot."""

import json
from typing import Any, Callable

from langchain.agents.middleware import AgentMiddleware, AgentState
from langchain_core.messages import SystemMessage, ToolMessage
from langchain.tools.tool_node import ToolCallRequest
from langgraph.types import interrupt, Command

from . import db
from .tools import CustomerContext


class RefundConfirmationMiddleware(AgentMiddleware):
    """Human-in-the-loop middleware for requiring confirmation before refund requests.

    Uses wrap_tool_call to intercept the request_refund tool and ask for customer
    confirmation before executing.
    """

    def __init__(self):
        """Initialize middleware with no additional tools."""
        super().__init__()
        self.tools = []

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        """Intercept request_refund tool and request confirmation."""
        tool_name = request.tool_call["name"]

        # Only intercept request_refund
        if tool_name != "request_refund":
            return handler(request)

        # Build HITLRequest for Studio UI
        from langchain.agents.middleware.human_in_the_loop import HITLRequest

        hitl_request = HITLRequest(
            action_requests=[{
                "name": tool_name,
                "args": request.tool_call["args"],
                "description": f"Please confirm your refund request. Tool: {tool_name} Args: {request.tool_call['args']}",
            }],
            review_configs=[{
                "action_name": tool_name,
                "allowed_decisions": ["approve", "reject"],
            }],
        )

        # Interrupt and wait for customer response
        response = interrupt(hitl_request)

        # Handle various input formats (int, string, dict)
        response = self._normalize_response(response)

        # Process decision
        decision = response["decisions"][0]
        decision_type = decision.get("type")

        if decision_type == "approve":
            return handler(request)  # Execute tool
        elif decision_type == "reject":
            invoice_id = request.tool_call["args"].get("invoice_id", "unknown")
            return ToolMessage(
                content=f"REFUND REJECTED: The customer has declined the refund request for invoice {invoice_id}. "
                       f"The refund is NOT being submitted. Tell the customer that you've cancelled the refund request "
                       f"and offer other assistance if needed.",
                tool_call_id=request.tool_call["id"],
                name=tool_name,
            )

        # Fallback: execute normally
        return handler(request)

    def _normalize_response(self, response: Any) -> dict:
        """Normalize various response formats to standard decision format."""
        if isinstance(response, (int, float)):
            # Number input: 0=approve, 1=reject (Studio UI mapping)
            decision_map = {0: "approve", 1: "reject"}
            decision_type = decision_map.get(int(response), "approve")
            return {"decisions": [{"type": decision_type}]}

        elif isinstance(response, str):
            response = response.strip().lower()
            # Simple word input or numeric string
            if response in ("0", "approve", "yes", "y"):
                return {"decisions": [{"type": "approve"}]}
            elif response in ("1", "reject", "no", "n"):
                return {"decisions": [{"type": "reject"}]}
            else:
                # Try parsing as JSON
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    raise ValueError(
                        f"Invalid HITL response: '{response}'. "
                        f"Use: 0/approve/yes to confirm, 1/reject/no to cancel, or full JSON."
                    )

        # Already in dict format
        return response

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Any],
    ) -> ToolMessage | Command[Any]:
        """Async version of wrap_tool_call."""
        tool_name = request.tool_call["name"]

        # Only intercept request_refund
        if tool_name != "request_refund":
            return await handler(request)

        # Build HITLRequest for Studio UI
        from langchain.agents.middleware.human_in_the_loop import HITLRequest

        hitl_request = HITLRequest(
            action_requests=[{
                "name": tool_name,
                "args": request.tool_call["args"],
                "description": f"Please confirm your refund request. Tool: {tool_name} Args: {request.tool_call['args']}",
            }],
            review_configs=[{
                "action_name": tool_name,
                "allowed_decisions": ["approve", "reject"],
            }],
        )

        # Interrupt and wait for customer response
        response = interrupt(hitl_request)

        # Handle various input formats (int, string, dict)
        response = self._normalize_response(response)

        # Process decision
        decision = response["decisions"][0]
        decision_type = decision.get("type")

        if decision_type == "approve":
            return await handler(request)  # Execute tool
        elif decision_type == "reject":
            invoice_id = request.tool_call["args"].get("invoice_id", "unknown")
            return ToolMessage(
                content=f"REFUND REJECTED: The customer has declined the refund request for invoice {invoice_id}. "
                       f"The refund is NOT being submitted. Tell the customer that you've cancelled the refund request "
                       f"and offer other assistance if needed.",
                tool_call_id=request.tool_call["id"],
                name=tool_name,
            )

        # Fallback: execute normally
        return await handler(request)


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
