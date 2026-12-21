"""Application layer: tool registry + bounded agent loop (plan -> act -> observe)."""
from __future__ import annotations

from typing import Callable, Protocol

from .domain import AgentState, ToolCall, ToolResult
from .guardrails import check_input, check_output

ToolFn = Callable[..., str]


class PlannerPort(Protocol):
    """Decides the next action: a ToolCall, or a final answer string."""
    def next_action(self, state: AgentState) -> ToolCall | str: ...


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolFn] = {}

    def register(self, name: str, fn: ToolFn) -> None:
        self._tools[name] = fn

    @property
    def names(self) -> list[str]:
        return sorted(self._tools)

    def call(self, call: ToolCall) -> ToolResult:
        fn = self._tools.get(call.name)
        if fn is None:  # guardrail: unknown tools never execute
            return ToolResult(call.name, f"unknown tool: {call.name}", ok=False)
        try:
            return ToolResult(call.name, str(fn(**call.arguments)))
        except Exception as exc:  # tool errors are observations, not crashes
            return ToolResult(call.name, f"tool error: {exc}", ok=False)


class AgentOrchestrator:
    """Bounded ReAct-style loop with memory and a hard step cap."""

    def __init__(self, planner: PlannerPort, tools: ToolRegistry,
                 max_steps: int = 6) -> None:
        self._planner, self._tools, self._max_steps = planner, tools, max_steps
        self.memory: list[str] = []

    def run(self, task: str) -> AgentState:
        gate = check_input(task)
        state = AgentState(task=gate.text or task)
        if not gate.allowed:  # input guardrail: planner never sees it
            state.answer = f"Blocked by input guardrail: {gate.reason}."
            state.stopped_reason = "guardrail_blocked"
            self.memory.append(f"{task} => {state.answer}")
            return state
        for step in range(1, self._max_steps + 1):
            action = self._planner.next_action(state)
            if isinstance(action, str):
                state.answer = action
                state.stopped_reason = "final_answer"
                break
            result = self._tools.call(action)
            state.results.append(result)
            state.steps.append(f"step {step}: {action.name} -> {result.output}")
        else:
            state.stopped_reason = "max_steps_reached"
            state.answer = "Stopped: step budget exhausted."
        state.answer = check_output(state.answer).text  # PII redaction
        self.memory.append(f"{task} => {state.answer}")
        return state
