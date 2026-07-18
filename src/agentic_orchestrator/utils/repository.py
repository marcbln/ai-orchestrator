import glob
import re
from pathlib import Path
from typing import Any, Dict, List


def find_files_matching(root_dir: str, pattern: str) -> List[str]:
    search_path = Path(root_dir).resolve()
    results: List[str] = []

    for p in glob.glob(str(search_path / "**" / pattern), recursive=True):
        p_path = Path(p).resolve()
        if search_path in p_path.parents or search_path == p_path:
            results.append(str(p_path.relative_to(search_path)))

    return results


def search_text_pattern(
    root_dir: str, query: str, file_filter: str | None = None,
) -> List[Dict[str, Any]]:
    search_path = Path(root_dir).resolve()
    matches: List[Dict[str, Any]] = []

    try:
        pattern = re.compile(query)
    except re.error as e:
        raise ValueError(f"Invalid regex query pattern: {str(e)}")

    if file_filter:
        files = [Path(root_dir) / f for f in find_files_matching(root_dir, file_filter)]
    else:
        files = [
            p for p in Path(root_dir).rglob("*")
            if p.is_file() and ".venv" not in p.parts and ".git" not in p.parts
        ]

    for file_path in files:
        resolved_file = file_path.resolve()
        if search_path not in resolved_file.parents and search_path != resolved_file:
            continue

        try:
            with open(resolved_file, "r", encoding="utf-8", errors="ignore") as f:
                for line_num, line in enumerate(f, 1):
                    if pattern.search(line):
                        matches.append({
                            "file": str(resolved_file.relative_to(search_path)),
                            "line": line_num,
                            "text": line.strip()
                        })
        except Exception:
            continue

    return matches


def read_file_content(root_dir: str, file_path: str) -> str:
    target = (Path(root_dir) / file_path).resolve()
    base = Path(root_dir).resolve()

    if base not in target.parents and base != target:
        raise PermissionError(
            f"Access denied: Path '{file_path}' lies outside the root sandbox."
        )

    if not target.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return target.read_text(encoding="utf-8")


def write_file_content(root_dir: str, file_path: str, content: str) -> str:
    target = (Path(root_dir) / file_path).resolve()
    base = Path(root_dir).resolve()

    if base not in target.parents and base != target:
        raise PermissionError("Access denied: Cannot write outside the workspace.")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Successfully wrote {len(content)} characters to '{file_path}'."


def patch_file_content(
    root_dir: str, file_path: str, original: str, replacement: str,
) -> str:
    target = (Path(root_dir) / file_path).resolve()
    base = Path(root_dir).resolve()

    if base not in target.parents and base != target:
        raise PermissionError(
            "Access denied: Cannot edit outside workspace boundaries."
        )

    content = target.read_text(encoding="utf-8")

    if original not in content:
        raise ValueError(
            (
                f"The original code segment was not found exactly as "
                f"requested in {file_path}. Verify spelling, white space, "
                "and indentation."
            )
        )

    updated = content.replace(original, replacement, 1)
    target.write_text(updated, encoding="utf-8")
    return f"Successfully applied code patch to '{file_path}'."
