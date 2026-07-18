import json
from dataclasses import dataclass
from typing import List, Optional

from pydantic import BaseModel, Field


class Subtask(BaseModel):
    id: str = Field(..., description="Unique alphanumeric ID (e.g., SUB-01)")
    title: str = Field(..., description="Short title of the task")
    description: str = Field(..., description="Detailed requirements of the work")
    assigned_to: str = Field(
        "coder",
        description="The role assigned: 'explorer' or 'coder'",
    )
    status: str = Field(
        "pending",
        description=(
            "Task state: 'pending', 'in-progress', "
            "'completed', 'failed'"
        ),
    )
    files_to_touch: List[str] = Field(
        default_factory=list,
        description="Target list of files",
    )
    result_summary: Optional[str] = Field(
        None,
        description="Summary report returned by the worker",
    )


class DecomposedPlan(BaseModel):
    title: str = Field(..., description="Overall title of the parsed plan")
    objectives: List[str] = Field(
        ...,
        description="Primary deliverables/goals identified",
    )
    subtasks: List[Subtask] = Field(
        ...,
        description="Linear list of action tasks",
    )


@dataclass
class AgentDeps:
    root_dir: str
    api_key: str
    base_url: str
    model_name: str
    todo_list: List[Subtask]
    auto_approve: bool = False
    state_file_path: Optional[str] = None

    def persist_state(self) -> None:
        if not self.state_file_path:
            return
        state_data = {
            "subtasks": [task.model_dump() for task in self.todo_list]
        }
        try:
            with open(self.state_file_path, "w", encoding="utf-8") as f:
                json.dump(state_data, f, indent=2)
        except Exception:
            pass
