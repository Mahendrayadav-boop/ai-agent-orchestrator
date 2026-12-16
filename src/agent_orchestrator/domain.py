"""Domain layer: messages, tool calls, agent state."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict


@dataclass(frozen=True)
class ToolResult:
    name: str
    output: str
    ok: bool = True


@dataclass
class AgentState:
    task: str
    steps: list[str] = field(default_factory=list)
    results: list[ToolResult] = field(default_factory=list)
    answer: str = ""
    stopped_reason: str = ""
