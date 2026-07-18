from pydantic_ai import Agent, RunContext

from ..config import get_configured_model
from ..utils import repository
from .dependencies import AgentDeps

explorer_agent = Agent(
    model=get_configured_model(),
    deps_type=AgentDeps,
    system_prompt=(
        "You are an expert repository explorer. Your objective is to discover "
        "code patterns, locate specific definitions, and find file paths "
        "required to fulfill subtasks. Use your search and locate tools "
        "carefully, gather complete context, and return a clear summary of "
        "your findings to the orchestrator. Do NOT write or modify files."
    )
)


@explorer_agent.tool
async def find_files(ctx: RunContext[AgentDeps], pattern: str) -> str:
    files = repository.find_files_matching(ctx.deps.root_dir, pattern)
    if not files:
        return "No files matched."
    return "\n".join(files)


@explorer_agent.tool
async def search_content(
    ctx: RunContext[AgentDeps], query: str, file_filter: str | None = None,
) -> str:
    try:
        matches = repository.search_text_pattern(ctx.deps.root_dir, query, file_filter)
    except Exception as e:
        return f"Pattern search failed: {str(e)}"

    if not matches:
        return "No occurrences found."

    formatted = []
    for m in matches[:50]:
        formatted.append(f"[{m['file']} Line {m['line']}]: {m['text']}")

    if len(matches) > 50:
        formatted.append(f"... (Truncated {len(matches) - 50} more occurrences)")

    return "\n".join(formatted)


@explorer_agent.tool
async def inspect_file(ctx: RunContext[AgentDeps], file_path: str) -> str:
    try:
        return repository.read_file_content(ctx.deps.root_dir, file_path)
    except Exception as e:
        return f"Error reading file {file_path}: {str(e)}"
