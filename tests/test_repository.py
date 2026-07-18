import os
from pathlib import Path

import pytest

from agentic_orchestrator.utils import repository


def test_file_write_and_read(tmp_path: Path) -> None:
    workspace = str(tmp_path)
    file_rel = "src/module.py"
    content = "print('Hello Agentic World')"

    msg = repository.write_file_content(workspace, file_rel, content)
    assert "Successfully wrote" in msg

    read_back = repository.read_file_content(workspace, file_rel)
    assert read_back == content


def test_sandbox_escape_denied(tmp_path: Path) -> None:
    workspace = str(tmp_path / "workspace")
    os.makedirs(workspace)

    with pytest.raises(PermissionError):
        repository.read_file_content(workspace, "../outside.txt")
