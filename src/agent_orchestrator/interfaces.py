"""Composition root + CLI demo."""
from .application import AgentOrchestrator, ToolRegistry
from .infrastructure import FakePlannerLLM, calculator, weather, web_search


def build_agent(max_steps: int = 6) -> AgentOrchestrator:
    tools = ToolRegistry()
    tools.register("calculator", calculator)
    tools.register("weather", weather)
    tools.register("web_search", web_search)
    return AgentOrchestrator(FakePlannerLLM(), tools, max_steps=max_steps)


def main() -> None:
    agent = build_agent()
    for task in ["calculate 128 * 46 + 7", "weather in Dallas",
                 "search for agentic AI patterns"]:
        state = agent.run(task)
        print(f"Task: {task}")
        for step in state.steps:
            print(f"  {step}")
        print(f"  Answer: {state.answer} ({state.stopped_reason})\n")
    print(f"Memory entries: {len(agent.memory)}")


if __name__ == "__main__":
    main()
