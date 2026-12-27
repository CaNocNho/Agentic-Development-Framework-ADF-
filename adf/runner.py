"""Explicitly launch a supported interactive coding agent."""
from pathlib import Path
import shutil
import subprocess


def command(root: Path, task_id: str, classification: str, route: str,
            agent: str = "auto", local_provider: str | None = None,
            which=shutil.which) -> list[str]:
    if route not in {"cloud", "local"}:
        raise ValueError("--run requires --route cloud or local")
    if classification not in {"public", "internal", "restricted"}:
        raise ValueError("Invalid classification")
    if route == "cloud" and classification != "public":
        raise ValueError("Cloud route requires explicitly public task data")
    if agent not in {"auto", "codex", "claude"}:
        raise ValueError("Unsupported agent")
    selected = agent
    if selected == "auto":
        selected = "codex" if which("codex") else "claude" if which("claude") else ""
    executable = which(selected) if selected else None
    if not executable:
        raise ValueError("No supported agent CLI found")
    if route == "local" and (selected != "codex" or local_provider not in {"ollama", "lmstudio"}):
        raise ValueError("Local route requires Codex --oss and --local-provider ollama or lmstudio")
    if route == "cloud" and local_provider:
        raise ValueError("--local-provider is only valid with local route")
    prompt = (
        f"Work on ADF task {task_id} in this repository. Read .adf/tasks/{task_id}.json "
        "and the active project instructions. Classify and inspect relevant files; "
        "do not load unrelated memory or secrets. Clarify acceptance criteria, "
        "record planned paths before editing, and ask for a decision on material "
        "architecture, data, auth, dependency or scope choices. For minor choices, "
        "implement the smallest complete MVP with regression tests and concise "
        "evidence. Update the task checkpoint. Do not commit, push or deploy."
    )
    if selected == "codex":
        args = [executable, "--cd", str(root), "--sandbox", "workspace-write"]
        if route == "local":
            args += ["--oss", "--local-provider", local_provider]
        return args + [prompt]
    return [executable, "--permission-mode", "default", prompt]


def launch(root: Path, task_id: str, classification: str, route: str,
           agent: str = "auto", local_provider: str | None = None) -> int:
    args = command(root, task_id, classification, route, agent, local_provider)
    return subprocess.run(args, cwd=root, check=False).returncode
