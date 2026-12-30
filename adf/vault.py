"""Copy generated Graphify notes into a shared vault without touching hand-written notes."""
import hashlib
import json
from pathlib import Path
import re
import shutil


DEFAULT_VAULT = Path(r"D:\vinhvn\AI-Knowledge\Agent-Knowledge")


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sync_vault(repo: Path, generated: Path, vault_root: Path = DEFAULT_VAULT) -> dict:
    repo = repo.resolve()
    if vault_root.is_symlink():
        raise ValueError("Shared Obsidian vault is symlinked")
    vault_root = vault_root.resolve()
    if not vault_root.is_dir():
        raise ValueError("Shared Obsidian vault is missing or symlinked")
    slug = re.sub(r"[^a-zA-Z0-9_-]", "-", repo.name)[:50]
    key = hashlib.sha256(str(repo).casefold().encode()).hexdigest()[:8]
    destination = vault_root / "ADF" / f"{slug}-{key}" / "generated"
    manifest = destination.parent / "adf-generated.json"
    if (destination.is_symlink() or manifest.is_symlink() or
            any(parent.is_symlink() for parent in destination.parents if parent.is_relative_to(vault_root))):
        raise ValueError("Symlinked vault destination")
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    if not isinstance(old, dict) or (destination.exists() and not manifest.is_file()):
        raise ValueError("Existing generated folder has no valid ADF manifest")
    files = [p for p in generated.rglob("*") if p.is_file()]
    if generated.is_symlink() or any(p.is_symlink() or any(q.is_symlink() for q in p.parents if q.is_relative_to(generated)) for p in files):
        raise ValueError("Symlinked Graphify output")
    for path in files:
        relative = path.relative_to(generated).as_posix()
        target = destination / relative
        if (target.is_symlink() or any(parent.is_symlink() for parent in target.parents if parent.is_relative_to(destination)) or
                (target.exists() and old.get(relative) != _hash(target))):
            raise ValueError(f"Hand-edited or unmanaged vault file preserved: {relative}")
    destination.mkdir(parents=True, exist_ok=True)
    current = old.copy()
    for path in files:
        relative = path.relative_to(generated).as_posix()
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        current[relative] = _hash(target)
    manifest.write_text(json.dumps(current,ensure_ascii=False,indent=2) + "\n",encoding="utf-8")
    return {"vault": str(destination), "files": len(files)}
