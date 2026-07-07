from typing import Optional
from dataclasses import dataclass, field


@dataclass
class ToolResult:
    tool_name: str
    output: dict
    error: Optional[str] = None
    latency_ms: float = 0.0


@dataclass
class AgentResponse:
    agent_used: str
    result: dict
    tool_calls: list = field(default_factory=list)
    total_latency_ms: float = 0.0


def run_agent(query: str) -> AgentResponse:
    """
    Entry point for the LangGraph-based risk agent.
    Routes to the appropriate tool based on query intent.
    """
    from app.agents.router import route_query
    return route_query(query)
