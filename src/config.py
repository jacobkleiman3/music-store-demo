"""Configuration for prototype vs production agent versions."""

import os

# Agent version: "prototype" or "production"
AGENT_VERSION = os.getenv("AGENT_VERSION", "production")

# LangSmith project routing
LANGSMITH_PROJECTS = {
    "prototype": "customer-support-prototype",
    "production": "customer-support-production",
}


def get_langsmith_project() -> str:
    """Get the LangSmith project name for current agent version."""
    return LANGSMITH_PROJECTS.get(AGENT_VERSION, LANGSMITH_PROJECTS["production"])


def set_langsmith_project():
    """Set LANGSMITH_PROJECT environment variable based on agent version."""
    os.environ["LANGSMITH_PROJECT"] = get_langsmith_project()


def get_agent_version() -> str:
    """Get current agent version."""
    return AGENT_VERSION


# Set project on module import
set_langsmith_project()
