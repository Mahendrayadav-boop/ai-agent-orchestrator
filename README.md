# AI Agent Orchestrator

> A bounded plan-act-observe agent loop with tool calling, memory, and hard guardrails.

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-brightgreen)](#running-tests)

## Overview

A minimal but production-shaped agent runtime: a planner decides the next action, tools execute through a registry that blocks unknown tools, observations feed back into state, and a hard step cap guarantees termination. The default planner is a deterministic fake LLM, so the whole loop is unit-testable offline; a real function-calling model plugs in behind the same `PlannerPort`.

This project runs **fully offline with no API keys**: a deterministic fake/mock
LLM provider is the default, and real providers plug in behind the same port
(interface) without touching the domain or application layers.

## Architecture

```mermaid
flowchart LR
    T[Task] --> P[Planner port]
    P -->|ToolCall| R[Tool registry]
    R --> O[Observation]
    O --> P
    P -->|final answer| A[Answer]
    P -.->|step cap| S[Stopped safely]
```

The codebase follows **clean architecture**:

| Layer | Responsibility | Depends on |
|---|---|---|
| `domain` | Entities, value objects, core rules | nothing |
| `application` | Use cases / orchestration, ports (interfaces) | domain |
| `infrastructure` | Adapters: fake LLM, stores, tools | domain, application ports |
| `interfaces` | CLI entry point (composition root) | all layers |

Dependencies point inward only. Swapping the fake LLM for Azure OpenAI,
OpenAI, or a local model means writing one new adapter in `infrastructure`.

## Features

- ReAct-style plan → act → observe loop with explicit state
- Tool registry with allow-listing (unknown tools never execute)
- Safe AST-based calculator — no `eval`, injection-proof
- Hard max-steps guardrail + conversation memory
- Tool failures become observations instead of crashes

## Tech Stack

- Python 3.11+ (standard library only at runtime)
- pytest for tests
- Planner port ready for Azure OpenAI / OpenAI function calling

## Quickstart

```bash
git clone https://github.com/Mahendrayadav-boop/ai-agent-orchestrator.git
cd ai-agent-orchestrator
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run the demo (no API key needed)
PYTHONPATH=src python -m agent_orchestrator.interfaces
```

## Running Tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Project Structure

```
ai-agent-orchestrator/
├── src/agent_orchestrator/
│   ├── domain.py          # ToolCall, ToolResult, AgentState
│   ├── application.py     # ToolRegistry, AgentOrchestrator
│   ├── infrastructure.py  # Tools + FakePlannerLLM
│   └── interfaces.py      # CLI composition root
├── tests/test_orchestrator.py
├── requirements.txt
└── README.md
```

## Design Decisions

- **Allow-listed tools** — the registry is the security boundary; planners can only call registered tools.
- **Step budget as guardrail** — runaway loops are impossible by construction, not by prompt.
- **Errors as observations** — the agent sees tool failures and can recover, mirroring real agent runtimes.

## Roadmap

- [ ] Azure OpenAI function-calling planner adapter
- [ ] Parallel tool calls with timeouts
- [ ] Persistent memory (Redis / Cosmos DB)
- [ ] Tracing + eval suite for tool-selection accuracy

## Author

**Mahendra Yadav** — AI Engineer (GenAI & RAG Systems, Production ML, Azure · AWS)
Website: https://mahendra-yadav-ai.netlify.app

## License

MIT — see [LICENSE](LICENSE).
