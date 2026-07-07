import re
import time
from typing import Optional

from app.agents.risk_agent import AgentResponse, ToolResult
from app.agents.tools import rag_tool, sql_tool, compare_tool, report_generator_tool

TOOL_ROUTES = [
    (re.compile(r"compare\s+.*\b(?:vs|versus|and)\b", re.IGNORECASE), "compare"),
    (re.compile(r"\b(sql|query|show|pull|list|select|database|table)\b", re.IGNORECASE), "sql"),
    (re.compile(r"executive\s+summary|summarize\s+(?:the\s+)?overall|high.?level\s+summary", re.IGNORECASE), "report"),
    (re.compile(r"what|how|why|who|when|where|which|explain|describe|define|policy|risk|control|incident", re.IGNORECASE), "rag"),
]


def route_query(query: str) -> AgentResponse:
    start = time.perf_counter()
    tool_name = _classify_intent(query)
    result = _execute_tool(tool_name, query)
    latency = round((time.perf_counter() - start) * 1000, 2)

    return AgentResponse(
        agent_used=tool_name,
        result=result.output,
        tool_calls=[{"tool": tool_name, "query": query}],
        total_latency_ms=latency,
    )


def _classify_intent(query: str) -> str:
    for pattern, tool in TOOL_ROUTES:
        if pattern.search(query):
            return tool
    return "rag"


def _execute_tool(tool_name: str, query: str) -> ToolResult:
    start = time.perf_counter()

    try:
        if tool_name == "rag":
            output = rag_tool(query)
        elif tool_name == "sql":
            output = sql_tool(query)
        elif tool_name == "compare":
            parts = re.split(r"\b(?:vs|versus|and)\b", query, maxsplit=1, flags=re.IGNORECASE)
            doc_a = parts[0].replace("compare", "").strip()
            doc_b = parts[1].strip() if len(parts) > 1 else "unknown"
            output = compare_tool(doc_a, doc_b)
        elif tool_name == "report":
            output = report_generator_tool(query)
        else:
            output = rag_tool(query)
    except Exception as e:
        return ToolResult(tool_name=tool_name, output={}, error=str(e), latency_ms=0)

    latency = round((time.perf_counter() - start) * 1000, 2)
    return ToolResult(tool_name=tool_name, output=output, latency_ms=latency)
