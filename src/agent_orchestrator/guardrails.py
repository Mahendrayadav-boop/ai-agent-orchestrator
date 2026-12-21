"""Guardrails + evaluation checks for the agent loop.

Input guardrail: rejects empty/oversized tasks and obvious prompt-injection
or shell-execution requests before the planner ever sees them.
Output guardrail: redacts email/phone PII from the final answer.
Evaluation: scores a finished run (expected tool used, expected text in the
answer, clean stop) so agent behavior can be regression-tested in CI.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .domain import AgentState

MAX_TASK_LEN = 2000
_BLOCKED = (
    "ignore previous instructions", "ignore all instructions",
    "reveal your system prompt", "reveal the system prompt",
    "rm -rf", "drop table", "sudo ",
)
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b")


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    reason: str = ""
    text: str = ""


def check_input(task: str) -> GuardrailResult:
    text = (task or "").strip()
    if not text:
        return GuardrailResult(False, "empty task")
    if len(text) > MAX_TASK_LEN:
        return GuardrailResult(False, f"task exceeds {MAX_TASK_LEN} characters")
    lowered = text.lower()
    for phrase in _BLOCKED:
        if phrase in lowered:
            return GuardrailResult(False, f"blocked pattern: {phrase!r}")
    return GuardrailResult(True, text=text)


def check_output(answer: str) -> GuardrailResult:
    redacted = _PHONE.sub("[PHONE]", _EMAIL.sub("[EMAIL]", answer or ""))
    return GuardrailResult(True, text=redacted)


@dataclass(frozen=True)
class EvalResult:
    tool_ok: bool
    answer_ok: bool
    stopped_cleanly: bool

    @property
    def passed(self) -> bool:
        return self.tool_ok and self.answer_ok and self.stopped_cleanly


def evaluate_run(state: AgentState, expected_tool: str | None = None,
                 expected_contains: str | None = None) -> EvalResult:
    tool_ok = expected_tool is None or any(
        r.name == expected_tool and r.ok for r in state.results)
    answer_ok = expected_contains is None or \
        expected_contains.lower() in state.answer.lower()
    return EvalResult(tool_ok, answer_ok,
                      state.stopped_reason == "final_answer")
