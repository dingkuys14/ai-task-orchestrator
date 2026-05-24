# AI Multi-Agent Task Orchestrator

A production-grade multi-agent system that decomposes complex tasks into sub-tasks, assigns them to specialized AI agents, and orchestrates results using long-chain reasoning.

## Architecture

```
┌─────────────────────────────────────────────────┐
│              Task Orchestrator                   │
│  (Decomposer → Router → Aggregator)             │
├─────────┬──────────┬──────────┬─────────────────┤
│  Code   │  Review  │  Test    │  Documentation  │
│  Agent  │  Agent   │  Agent   │  Agent          │
├─────────┴──────────┴──────────┴─────────────────┤
│           LLM Reasoning Layer                   │
│     (MiMo V2.5 / Claude / DeepSeek)            │
└─────────────────────────────────────────────────┘
```

## How It Works

1. **Task Decomposition** — Complex task is broken into atomic sub-tasks using LLM reasoning
2. **Agent Routing** — Each sub-task is routed to the most appropriate specialist agent
3. **Parallel Execution** — Agents work concurrently with dependency-aware scheduling
4. **Result Aggregation** — Outputs are merged, cross-validated, and quality-checked
5. **Feedback Loop** — Failed tasks trigger re-execution with adjusted context

## Specialist Agents

| Agent | Role | Model Strategy |
|-------|------|----------------|
| **Code Writer** | Generates implementation code | MiMo V2.5 (reasoning) |
| **Code Reviewer** | Security, bugs, best practices | Claude Sonnet (analysis) |
| **Test Generator** | Unit/integration test creation | DeepSeek (fast iteration) |
| **Doc Writer** | API docs, README, comments | MiMo V2.5 (multilingual) |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the orchestrator
python -m orchestrator.main --task "Build a REST API for user management"

# Run tests
pytest tests/ -v
```

## API Usage

```python
from orchestrator import TaskOrchestrator

orchestrator = TaskOrchestrator(
    llm_provider="mimo",
    max_parallel_agents=4,
    retry_on_failure=True
)

result = await orchestrator.execute(
    task="Create a rate limiter middleware with Redis backend",
    context={"language": "python", "framework": "fastapi"}
)

print(result.summary)
print(result.artifacts)  # Generated code, tests, docs
```

## Configuration

Environment variables:
- `MIMO_API_KEY` — Xiaomi MiMo API key
- `LLM_MODEL` — Primary model (default: `mimo-v2.5-pro`)
- `MAX_AGENTS` — Max parallel agents (default: `4`)
- `LOG_LEVEL` — Logging verbosity (default: `INFO`)

## Tech Stack

- **Runtime:** Python 3.11+
- **LLM Gateway:** OpenAI-compatible API (MiMo V2.5)
- **Task Queue:** asyncio with dependency graph
- **Storage:** SQLite for task history & metrics
- **Dashboard:** Next.js 14 (real-time monitoring)

## License

MIT
