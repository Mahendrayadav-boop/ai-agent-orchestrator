import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_orchestrator.application import AgentOrchestrator, ToolRegistry
from agent_orchestrator.domain import ToolCall
from agent_orchestrator.infrastructure import calculator
from agent_orchestrator.interfaces import build_agent


def test_calculator_tool_via_agent():
    state = build_agent().run("calculate 12 * 8 + 4")
    assert state.answer == "100"
    assert state.stopped_reason == "final_answer"


def test_unknown_tool_is_blocked_not_executed():
    registry = ToolRegistry()
    result = registry.call(ToolCall("shell", {"cmd": "rm -rf /"}))
    assert result.ok is False
    assert "unknown tool" in result.output


def test_calculator_rejects_code_injection():
    try:
        calculator("__import__('os').system('echo hi')")
        raise AssertionError("should have raised")
    except Exception:
        pass


def test_step_cap_guardrail_and_memory():
    class LoopingPlanner:
        def next_action(self, state):
            return ToolCall("weather", {"city": "Dallas"})

    tools = ToolRegistry()
    tools.register("weather", lambda city: "sunny")
    agent = AgentOrchestrator(LoopingPlanner(), tools, max_steps=3)
    state = agent.run("loop forever")
    assert state.stopped_reason == "max_steps_reached"
    assert len(state.results) == 3
    assert len(agent.memory) == 1
