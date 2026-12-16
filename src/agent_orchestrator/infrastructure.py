"""Infrastructure: safe calculator, mock weather/search tools, fake planner LLM."""
from __future__ import annotations

import ast
import operator
import re

from .domain import AgentState, ToolCall

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow}


def calculator(expression: str) -> str:
    """Evaluate arithmetic safely via AST — never eval()."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("unsupported expression")
    return str(ev(ast.parse(expression, mode="eval")))


def weather(city: str) -> str:
    return f"{city}: 72F, clear skies (mock data)"


def web_search(query: str) -> str:
    return f"Top result for '{query}': summary from mock search index."


class FakePlannerLLM:
    """Deterministic planner: routes by intent, then answers from observations.

    Replace with an Azure OpenAI / OpenAI function-calling adapter behind
    PlannerPort for real tool-calling behavior.
    """

    def next_action(self, state: AgentState) -> ToolCall | str:
        task = state.task.lower()
        done = {r.name for r in state.results}
        if "calculate" in task and "calculator" not in done:
            expr = re.search(r"[0-9][0-9+\-*/(). ]*", state.task)
            return ToolCall("calculator", {"expression": expr.group(0).strip() if expr else "0"})
        if "weather" in task and "weather" not in done:
            city = state.task.split("in")[-1].strip().strip("?.") or "Dallas"
            return ToolCall("weather", {"city": city.title()})
        if "search" in task and "web_search" not in done:
            return ToolCall("web_search", {"query": state.task})
        if state.results:
            return " | ".join(r.output for r in state.results)
        return f"I can help with calculations, weather, and search. Task noted: {state.task}"
