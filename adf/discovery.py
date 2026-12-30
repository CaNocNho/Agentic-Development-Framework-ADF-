"""Bounded skill discovery and repository lookup for an LLM caller."""
from pathlib import Path
import os
import re


def _within(root: Path, name: str) -> Path:
    from adf.cli import safe_path
    if not name or Path(name).is_absolute() or ".." in Path(name).parts or "\\" in name:
        raise ValueError("Use a repository-relative path")
    return safe_path(root, name)


def skill_catalog(source: Path, query: str = "", limit: int = 20) -> list[dict]:
    if limit < 1 or limit > 100:
        raise ValueError("limit must be 1..100")
    rows = []
    for group, base in (("adf", source / "skills"), ("external", source / "third_party/skills")):
        for path in sorted(base.glob("*/SKILL.md")):
            if path.is_symlink():
                continue
            head = path.read_text(encoding="utf-8")[:3000]
            name = re.search(r"(?m)^name:\s*(.+)$", head)
            description = re.search(r"(?m)^description:\s*(.*)$", head)
            desc = description.group(1).strip(' "') if description else ""
            if desc in {">-", "|", ">"}:
                after = head[description.end():].splitlines()
                desc = " ".join(line.strip() for line in after if line.startswith("  "))
            row = {"name": name.group(1).strip() if name else path.parent.name,
                   "group": group, "description": desc[:180]}
            if not query or query.casefold() in (row["name"] + " " + desc).casefold():
                rows.append(row)
    return rows[:limit]


def skill_read(source: Path, name: str, max_bytes: int = 16000,
               start_line: int = 1, count: int | None = None) -> str:
    if not re.fullmatch(r"[a-z0-9-]+", name) or max_bytes < 1 or start_line < 1 or (count is not None and not 1 <= count <= 200):
        raise ValueError("Invalid skill name or byte budget")
    matches = [base / name / "SKILL.md" for base in
               (source / "skills", source / "third_party/skills")]
    matches = [p for p in matches if p.is_file() and not p.is_symlink()]
    if len(matches) != 1:
        raise ValueError("Skill name missing or ambiguous")
    raw = matches[0].read_bytes()
    if count is not None:
        lines = raw.decode("utf-8").splitlines()
        raw = ("\n".join(lines[start_line - 1:start_line - 1 + count]) + "\n").encode("utf-8")
    if len(raw) > max_bytes:
        raise ValueError(f"Skill exceeds {max_bytes} bytes; read a bounded section")
    return raw.decode("utf-8")


def find_files(root: Path, pattern: str, limit: int = 30) -> list[str]:
    if len(pattern) > 100 or limit < 1 or limit > 500:
        raise ValueError("Invalid pattern or limit")
    blocked = {".git", ".adf", ".venv", "node_modules", "__pycache__", "data"}
    secret_names = {".env", "credentials.json", "secrets.json", "id_rsa", "id_ed25519"}
    found = []
    for directory, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in blocked and not (Path(directory)/d).is_symlink()]
        for name in files:
            path = Path(directory) / name
            if len(found) >= limit:
                return found
            if (not path.is_symlink() and name.casefold() not in secret_names | blocked and
                    not name.casefold().startswith(".env.") and
                    path.suffix.casefold() not in {".key", ".pem", ".pfx", ".p12"} and
                    pattern.casefold() in name.casefold()):
                found.append(path.relative_to(root).as_posix())
    return found


def find_text(root: Path, query: str, limit: int = 20) -> list[dict]:
    if not query or len(query) > 200 or limit < 1 or limit > 100:
        raise ValueError("Invalid query or limit")
    results = []
    for name in find_files(root, "", 500):
        path = _within(root, name)
        if path.stat().st_size > 200_000 or path.suffix not in {".py", ".js", ".ts", ".md", ".json", ".bat", ".cmd", ".txt"}:
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if query.casefold() in line.casefold():
                results.append({"path": name, "line": line_no, "text": line[:200]})
                if len(results) >= limit:
                    return results
    return results


def excerpt(root: Path, name: str, line: int = 1, count: int = 30) -> dict:
    if line < 1 or count < 1 or count > 100:
        raise ValueError("Invalid excerpt range")
    path = _within(root, name)
    if not path.is_file() or path.stat().st_size > 500_000:
        raise ValueError("Missing or oversized file")
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return {"path": name, "start": line, "lines": lines[line - 1:line - 1 + count]}
