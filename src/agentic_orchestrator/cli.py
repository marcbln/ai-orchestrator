import sys

import typer
from rich.console import Console
from rich.panel import Panel

from .commands.run_cmd import run_orchestrator_plan
from .config import (
    CLI_CONTEXT_SETTINGS,
    DEFAULT_MODEL,
    OPENCODE_ZEN_BASE_URL,
    validate_environment,
)

app = typer.Typer(
    context_settings=CLI_CONTEXT_SETTINGS,
    no_args_is_help=True,
)

console = Console()


@app.command()
def run(
    plan: str = typer.Option(
        ..., "--plan", "-p",
        help="Path to the markdown implementation plan file",
    ),
    workspace: str = typer.Option(
        ".", "--workspace", "-w",
        help="Repository path to act upon",
    ),
    auto_approve: bool = typer.Option(
        False, "--yes", "-y",
        help="Auto-approve all code-modifying steps without prompt",
    ),
    force_restart: bool = typer.Option(
        False, "--restart",
        help="Force restart execution, ignoring existing state file",
    ),
) -> None:
    try:
        validate_environment()
    except Exception as err:
        title = "Initialization Blocked"
        console.print(Panel(
            f"[bold red]Configuration Error:[/]\n{str(err)}",
            title=title,
        ))
        sys.exit(1)

    console.print(Panel(
        f"[green]Using Provider:[/] OpenCode Zen\n"
        f"[green]Endpoint:[/] {OPENCODE_ZEN_BASE_URL}\n"
        f"[green]Model:[/] {DEFAULT_MODEL}\n"
        f"[green]Workspace root:[/] {workspace}\n"
        f"[green]Auto Approve:[/] {auto_approve}",
        title="Agent Environment Configured"
    ))

    run_orchestrator_plan(
        plan_file=plan,
        workspace_dir=workspace,
        auto_approve=auto_approve,
        force_restart=force_restart
    )


def main() -> None:
    app()


if __name__ == "__main__":
    main()
