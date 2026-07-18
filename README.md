# Agentic Delegation Orchestrator (PydanticAI 2.0)

A highly resilient, multi-agent task orchestrator that parses markdown implementation plans into clean trees of subtasks and executes them recursively via dedicated subordinate agents.

## Key Features
1. **OrchestratorAgent**: Decomposes plans, handles execution loops, and ensures state convergence.
2. **ExplorationAgent**: Safe, read-only system discovery (`fd`, `rg`).
3. **CoderAgent**: Applies changes (exact diff patches or code creation) sequentially.
4. **Crash-Resilience**: Keeps an active `.orchestrator_state.json` file to safely resume execution after terminal drops or API disconnects.
5. **Interactive Approval Gate**: Requires step-by-step developer confirmation prior to running codebase write instructions.

## Installation

This project is configured using **`uv`**.

1. Create a virtual environment:
   ```bash
   uv venv
   ```
2. Activate and install in editable mode:
   ```bash
   source .venv/bin/activate && uv pip install -e ".[dev]"
   ```

## Setup API Keys
Sign in to **OpenCode Zen** (`https://opencode.ai/zen/v1`) and copy your API key:
```bash
export OPENCODE_API_KEY="your-key-here"
```

## Running an Implementation Plan
To execute a planned list of tasks on a repository workspace, run:
```bash
agentic-orchestrator run --plan ./plans/my-plan.md --workspace ../target-repo
```

To run without interactive user approvals:
```bash
agentic-orchestrator run --plan ./plans/my-plan.md --workspace ../target-repo --yes
```

To ignore previous states and force-restart execution:
```bash
agentic-orchestrator run --plan ./plans/my-plan.md --workspace ../target-repo --restart
```
