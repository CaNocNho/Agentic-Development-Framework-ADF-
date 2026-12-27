"""Create a small, reviewable project checkpoint for a new ADF task."""
import json
from datetime import datetime, timezone
from pathlib import Path
import re


def start(root: Path, request: str, task_id: str, classification: str = "restricted") -> Path:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("Repository directory does not exist")
    if not request.strip():
        raise ValueError("A task request is required")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", task_id):
        raise ValueError("Task ID must contain only letters, numbers, _ or -")
    if classification not in {"public", "internal", "restricted"}:
        raise ValueError("Invalid classification")
    memory = root / ".adf"
    tasks = memory / "tasks"
    target = tasks / f"{task_id}.json"
    if memory.is_symlink() or tasks.is_symlink() or target.is_symlink():
        raise ValueError("Symlinked memory paths are not supported")
    if target.exists():
        raise ValueError(f"Task already exists: {task_id}")
    index = memory / "index.json"
    if index.is_symlink():
        raise ValueError("Symlinked memory index is not supported")
    if index.exists():
        current = json.loads(index.read_text(encoding="utf-8"))
        if not isinstance(current, dict) or current.get("schema") != 1 or not isinstance(current.get("tasks"), list):
            raise ValueError("Unsupported memory index")
    else:
        current = {"schema": 1, "tasks": []}
    if task_id in current["tasks"]:
        raise ValueError(f"Task already indexed: {task_id}")
    tasks.mkdir(parents=True, exist_ok=True)
    task = {
        "schema": 1, "id": task_id, "request": request.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "classification": classification, "status": "intake",
        "approved_spec": None, "decisions": [], "planned_paths": [],
        "changed_paths": [], "checks": [], "blockers": [], "next_action": "Clarify goals and acceptance criteria",
    }
    target.write_text(json.dumps(task, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    current["tasks"].append(task_id)
    index.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def search(root: Path, query: str, limit: int = 10) -> list[dict]:
    """Search only indexed task summaries, returning bounded metadata."""
    if not query.strip() or limit < 1 or limit > 50:
        raise ValueError("Query and limit (1..50) are required")
    memory = root.resolve() / ".adf"
    index = memory / "index.json"
    if memory.is_symlink() or index.is_symlink() or not index.is_file():
        return []
    data = json.loads(index.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("tasks"), list):
        raise ValueError("Unsupported memory index")
    matches = []
    for task_id in data["tasks"]:
        if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", task_id):
            raise ValueError("Invalid task ID in memory index")
        task_path = memory / "tasks" / f"{task_id}.json"
        if task_path.is_symlink() or not task_path.is_file():
            continue
        task = json.loads(task_path.read_text(encoding="utf-8"))
        haystack = " ".join(str(task.get(key, "")) for key in ("request", "status", "next_action"))
        if query.casefold() in haystack.casefold():
            matches.append({"id": task_id, "status": task.get("status"),
                            "next_action": task.get("next_action"),
                            "path": f".adf/tasks/{task_id}.json"})
            if len(matches) >= limit:
                break
    return matches


def record_error(root: Path, error_id: str, symptom: str, evidence: str) -> Path:
    """Record an observed recurring failure without promoting a guessed rule."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", error_id):
        raise ValueError("Invalid error ID")
    if not symptom.strip() or not evidence.strip():
        raise ValueError("Symptom and evidence are required")
    memory = root.resolve() / ".adf"
    errors = memory / "errors"
    target = errors / f"{error_id}.json"
    if memory.is_symlink() or errors.is_symlink() or target.is_symlink():
        raise ValueError("Symlinked memory paths are not supported")
    if target.exists():
        raise ValueError(f"Error already exists: {error_id}")
    errors.mkdir(parents=True, exist_ok=True)
    record = {"schema": 1, "id": error_id, "classification": "restricted",
              "status": "observed", "symptom": symptom.strip(),
              "evidence": evidence.strip(), "verified_cause": None,
              "verified_fix": None, "created_at": datetime.now(timezone.utc).isoformat()}
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target
