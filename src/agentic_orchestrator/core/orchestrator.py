from pydantic_ai import Agent, RunContext
from rich.console import Console

from ..config import get_configured_model
from .coder import coder_agent
from .dependencies import AgentDeps, DecomposedPlan
from .explorer import explorer_agent

console = Console()

orchestrator_agent = Agent(
    model=get_configured_model(),
    deps_type=AgentDeps,
    system_prompt=(
        "You are a strategic multi-agent coordinator. Your goal is to analyze "
        "an execution plan, track progress on individual subtasks, and "
        "sequentially delegate actions to specialized subordinate agents "
        "(Explorer or Coder). You maintain state in ctx.deps.todo_list. "
        "Iterate until all tasks in your plan are 'completed'."
    )
)


@orchestrator_agent.tool
async def delegate_to_explorer(
    ctx: RunContext[AgentDeps], subtask_id: str, prompt: str,
) -> str:
    subtask = next((s for s in ctx.deps.todo_list if s.id == subtask_id), None)
    if not subtask:
        return f"Error: Subtask {subtask_id} not found."

    subtask.status = "in-progress"
    ctx.deps.persist_state()

    result = await explorer_agent.run(prompt, deps=ctx.deps)

    subtask.status = "completed"
    subtask.result_summary = result.output
    ctx.deps.persist_state()

    return f"Explorer subtask {subtask_id} marked complete. Result:\n{result.output}"


@orchestrator_agent.tool
async def delegate_to_coder(
    ctx: RunContext[AgentDeps], subtask_id: str, prompt: str,
) -> str:
    subtask = next((s for s in ctx.deps.todo_list if s.id == subtask_id), None)
    if not subtask:
        return f"Error: Subtask {subtask_id} not found."

    if not ctx.deps.auto_approve:
        console.print(
            f"\n[bold yellow]⚠️  Approval Required for {subtask_id}:[/] "
            f"{subtask.title}"
        )
        console.print(f"Details: {subtask.description}")
        confirm = input(
            "Approve execution of this coder subtask? (y/N): "
        ).strip().lower()
        if confirm != 'y':
            subtask.status = "failed"
            subtask.result_summary = "User denied execution permission."
            ctx.deps.persist_state()
            return f"Execution of subtask {subtask_id} aborted by user."

    subtask.status = "in-progress"
    ctx.deps.persist_state()

    result = await coder_agent.run(prompt, deps=ctx.deps)

    subtask.status = "completed"
    subtask.result_summary = result.output
    ctx.deps.persist_state()

    summary = (
        f"Coder subtask {subtask_id} executed successfully. "
        f"Summary:\n{result.output}"
    )
    return summary


plan_parser_agent = Agent(
    model=get_configured_model(),
    output_type=DecomposedPlan,
    system_prompt=(
        "You are an execution plan parser. Read the user implementation "
        "markdown and extract the plan name, general objectives, and "
        "partition it into a serial array of actionable explorer or coder "
        "subtasks. Output structured JSON matching DecomposedPlan."
    )
)
