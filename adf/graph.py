"""Build a local code graph and an optional Obsidian vault on explicit request."""
import os
from pathlib import Path
import shutil
import subprocess


def graph_build(root: Path, graphify_bin: str | None = None,
                obsidian: bool = False, vault_root: Path | None = None) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("Repository directory does not exist")
    memory = root / ".adf"
    if memory.is_symlink():
        raise ValueError("Symlinked ADF memory is not supported")
    graphify_bin = graphify_bin or os.environ.get("ADF_GRAPHIFY_BIN") or shutil.which("graphify")
    if not graphify_bin:
        raise ValueError("Graphify runtime unavailable; provide --graphify-bin once")
    executable = Path(graphify_bin).resolve()
    if not executable.is_file() or executable.suffix.lower() not in {".exe", ".com"}:
        raise ValueError("--graphify-bin must point to a local Graphify executable")
    graph_dir = memory / "graphify-out"
    vault_dir = memory / "architecture-vault"
    for path in (graph_dir, vault_dir):
        if path.is_symlink():
            raise ValueError(f"Symlinked output directory: {path}")
    env = os.environ.copy()
    env.update({"GRAPHIFY_OUT": ".adf/graphify-out", "GRAPHIFY_BACKEND": "none",
                "GRAPHIFY_QUERY_LOG_DISABLE": "1"})
    done = subprocess.run([str(executable), "extract", ".", "--code-only"], cwd=root,
                          env=env, capture_output=True, text=True)
    if done.returncode:
        raise ValueError(f"Graphify extract failed (exit {done.returncode}): {done.stderr[-1200:]}")
    graph = graph_dir / "graph.json"
    if not graph.is_file():
        raise ValueError("Graphify reported success without graph.json")
    result = {"graph": str(graph), "extract_exit_code": done.returncode}
    if obsidian:
        export = subprocess.run([str(executable), "export", "obsidian", "--graph", str(graph),
                                 "--dir", str(vault_dir)], cwd=root, env=env,
                                capture_output=True, text=True)
        if export.returncode:
            raise ValueError(f"Obsidian export failed (exit {export.returncode}): {export.stderr[-1200:]}")
        if not (vault_dir / "graph.canvas").is_file():
            raise ValueError("Obsidian export reported success without graph.canvas")
        from adf.vault import sync_vault, DEFAULT_VAULT
        result.update(sync_vault(root, vault_dir, vault_root or DEFAULT_VAULT))
    return result
