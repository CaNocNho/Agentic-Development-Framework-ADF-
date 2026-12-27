"""Install selected ADF skills into a target repository without overwriting files."""
from pathlib import Path
import re
import shutil


def install_skills(source_root: Path, target_repo: Path, agent: str = "codex",
                   external_skills: tuple[str, ...] = (), dry_run: bool = False) -> list[dict]:
    source_root = source_root.resolve()
    target_repo = target_repo.resolve()
    if agent not in {"codex", "claude", "both"}:
        raise ValueError("Agent must be codex, claude or both")
    if not target_repo.is_dir() or not (source_root / "skills").is_dir():
        raise ValueError("Target repo or ADF skill source is missing")
    core = sorted(p for p in (source_root / "skills").iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())
    if not core:
        raise ValueError("No ADF skills found")
    external = []
    for name in external_skills:
        if not re.fullmatch(r"[a-z0-9-]+", name):
            raise ValueError(f"Invalid external skill name: {name}")
        path = source_root / "third_party" / "skills" / name
        if not (path / "SKILL.md").is_file():
            raise ValueError(f"Unknown external skill: {name}")
        external.append(path)
    locations = []
    if agent in {"codex", "both"}:
        locations.append(target_repo / ".agents" / "skills")
    if agent in {"claude", "both"}:
        locations.append(target_repo / ".claude" / "skills")
    actions = []
    for destination in locations:
        if destination.parent.is_symlink() or destination.is_symlink():
            raise ValueError(f"Symlinked skill destination: {destination}")
        for skill in core + external:
            if skill.is_symlink() or any(p.is_symlink() for p in skill.rglob("*")):
                raise ValueError(f"Symlinked skill source: {skill}")
            target = destination / skill.name
            if target.is_symlink():
                raise ValueError(f"Symlinked installed skill: {target}")
            status = "preserved" if target.exists() else "would_copy" if dry_run else "copied"
            if status == "copied":
                destination.mkdir(parents=True, exist_ok=True)
                shutil.copytree(skill, target)
            actions.append({"skill": skill.name, "path": str(target), "status": status})
    return actions
