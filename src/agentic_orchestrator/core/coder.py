from pydantic_ai import Agent, RunContext

from ..config import get_configured_model
from ..utils import repository
from .dependencies import AgentDeps

coder_agent = Agent(
    model=get_configured_model(),
    deps_type=AgentDeps,
    system_prompt=(
        "You are a strategic, highly skilled software engineer. Your task is to "
        "execute subtask requirements by updating, creating, or deleting code "
        "files in the repository. Verify imports, ensure type safety, follow "
        "SOLID principles, and adhere to Python PEP8 styling. Return a strict "
        "list of exact modifications made."
    )
)


@coder_agent.tool
async def read_target_file(ctx: RunContext[AgentDeps], file_path: str) -> str:
    try:
        return repository.read_file_content(ctx.deps.root_dir, file_path)
    except Exception as e:
        return f"Error: {str(e)}"


@coder_agent.tool
async def write_new_file(
    ctx: RunContext[AgentDeps], file_path: str, content: str,
) -> str:
    try:
        return repository.write_file_content(ctx.deps.root_dir, file_path, content)
    except Exception as e:
        return f"Write Error: {str(e)}"


@coder_agent.tool
async def apply_patch(
    ctx: RunContext[AgentDeps],
    file_path: str,
    original_snippet: str,
    replacement_snippet: str,
) -> str:
    try:
        return repository.patch_file_content(
            ctx.deps.root_dir, file_path, original_snippet, replacement_snippet,
        )
    except Exception as e:
        err_msg = (
            f"Patch Error: {str(e)}. "
            "Try to check if original_snippet was exactly matching."
        )
        return err_msg
