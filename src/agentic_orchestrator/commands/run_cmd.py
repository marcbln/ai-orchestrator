import json
from pathlib import Path

from rich.console import Console
from rich.live import Live
from rich.table import Table

from ..config import DEFAULT_MODEL, OPENCODE_API_KEY, OPENCODE_ZEN_BASE_URL
from ..core.dependencies import AgentDeps, Subtask
from ..core.orchestrator import orchestrator_agent, plan_parser_agent

console = Console()


def render_todo_table(todo_list: list[Subtask]) -> Table:
    table = Table(title="Agentic Implementation To-Do Tracking", expand=True)
    table.add_column("ID", justify="center", style="cyan", no_wrap=True)
    table.add_column("Subtask Title", style="magenta")
    table.add_column("Assigned To", style="blue")
    table.add_column("Status", justify="center")
    table.add_column("Result Summary", style="dim")

    for t in todo_list:
        status_style = "yellow"
        if t.status == "completed":
            status_style = "bold green"
        elif t.status == "failed":
            status_style = "bold red"

        table.add_row(
            t.id,
            t.title,
            t.assigned_to,
            f"[{status_style}]{t.status}[/]",
            t.result_summary or ""
        )
    return table


def run_orchestrator_plan(
    plan_file: str,
    workspace_dir: str,
    auto_approve: bool = False,
    force_restart: bool = False
) -> None:
    plan_path = Path(plan_file)
    if not plan_path.exists():
        console.print(f"[bold red]Error: Plan file '{plan_file}' was not found.[/]")
        return

    workspace_path = Path(workspace_dir).resolve()
    state_file = workspace_path / ".orchestrator_state.json"

    content = plan_path.read_text(encoding="utf-8")
    todo_list: list[Subtask] = []
    objectives: list[str] = []
    title = "Execution Plan"

    if state_file.exists() and not force_restart:
        msg = (
            "[bold yellow]Detected previous execution state file. "
            "Resuming work progress...[/]"
        )
        console.print(msg)
        try:
            with open(state_file, "r", encoding="utf-8") as f:
                saved_data = json.load(f)
                todo_list = [Subtask(**task) for task in saved_data.get("subtasks", [])]
            console.print(
                f"Loaded {len(todo_list)} subtasks from previous execution session."
            )
        except Exception as e:
            console.print(
                f"[red]Could not parse state file: {str(e)}. "
                "Starting from fresh plan.[/]"
            )
            state_file.unlink(missing_ok=True)

    if not todo_list:
        msg = "[yellow]Phase 1:[/] Analyzing and decomposing implementation plan..."
        console.print(msg)
        parser_run = plan_parser_agent.run_sync(content)
        decomposed = parser_run.output
        title = decomposed.title
        objectives = decomposed.objectives
        todo_list = decomposed.subtasks

        state_data = {"subtasks": [task.model_dump() for task in todo_list]}
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(state_data, f, indent=2)

    deps = AgentDeps(
        root_dir=str(workspace_path),
        api_key=OPENCODE_API_KEY,
        base_url=OPENCODE_ZEN_BASE_URL,
        model_name=DEFAULT_MODEL,
        todo_list=todo_list,
        auto_approve=auto_approve,
        state_file_path=str(state_file)
    )

    with Live(render_todo_table(deps.todo_list), refresh_per_second=2) as live:
        prompt = (
            f"We are initiating or resuming execution of plan: '{title}'.\n"
            f"Objectives:\n" + "\n".join(f"- {o}" for o in objectives) + "\n\n"
            "Evaluate your current todo_list (ctx.deps.todo_list). Delegate "
            "tasks to explorer and coder agents sequentially based on dependencies. "
            "Resume from the first pending task if some are already completed. "
            "Report completion when all tasks are 'completed'."
        )

        orchestration_result = orchestrator_agent.run_sync(prompt, deps=deps)
        live.update(render_todo_table(deps.todo_list))

    if all(task.status == "completed" for task in deps.todo_list):
        state_file.unlink(missing_ok=True)
        console.print("\n[bold green]Orchestration Completed Successfully![/]")
    else:
        msg = (
            "\n[bold yellow]Orchestration paused or failed. "
            "State preserved for resumption.[/]"
        )
        console.print(msg)

    console.print(orchestration_result.output)
