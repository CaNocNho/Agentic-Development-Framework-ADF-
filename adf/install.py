"""Install selected ADF skills into a target repository without overwriting files."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys
from uuid import uuid4


def _skill_hash(path: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(file.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(file.read_bytes())
    return digest.hexdigest()


CODEX_INSTRUCTIONS = """# ADF trong Codex UI

- Với mỗi prompt mới, đọc `README.md`/spec và `.adf/` liên quan ở chế độ chỉ đọc. Dùng `adf.cmd skill-catalog --limit 13` để xem metadata 13 skill ADF; khi cần skill bên thứ ba, dùng `adf.cmd skill-catalog --query TU_KHOA --limit 5`. Chọn tối đa 3 skill, chỉ mở đúng skill đã chọn bằng `adf.cmd skill-read --name TEN`. Nếu skill quá lớn, đọc từng phần bằng `--start-line` và `--count`.
- Trước khi thực hiện, nêu tên skill, lý do ngắn, kế hoạch và file/lệnh dự kiến; dừng chờ người dùng duyệt một lần cho prompt đó. Chỉ khảo sát file liên quan trước khi duyệt; chưa sửa file, chạy app hoặc tạo graph. Nếu prompt mơ hồ, đề xuất 1–3 skill để người dùng chọn.
- Sau khi được duyệt, ưu tiên `.adf/`, README/spec; dùng `adf.cmd memory-search`, `find-files`, `find-text`, `excerpt` để truy vấn có giới hạn. Dùng `adf-graphify` cho quan hệ hàm. Không tự viết script truy vấn mới cho việc thông thường.
- Việc đọc repo/chạy app local dùng `adf-repo`. Việc sửa nhỏ không cần tạo task. Với việc dài hoặc cần bàn giao, tạo checkpoint trong `.adf/` bằng `adf.cmd start` từ CMD; dùng ID mới và không ghi đè task cũ.
- Trong Codex UI, luôn gọi `adf.cmd` ở root repo thay cho lệnh `adf` trần; launcher này không cần thêm CLI vào PATH và được ưu tiên nếu một skill cũ còn nhắc tới lệnh `adf`.
- Mặc định phân loại dữ liệu là `restricted`; chỉ đọc file liên quan, không gửi bí mật hoặc dữ liệu production. Quyết định lớn về kiến trúc, dữ liệu, auth, dependency hoặc phạm vi cần người dùng duyệt.
- Trước khi sửa code, nêu file dự kiến sửa; sau đó chạy test liên quan và báo lệnh/kết quả thực. Không tự commit, push, merge hoặc deploy.
- Nếu `adf.cmd` không chạy, báo blocker và dùng skill phù hợp cho phần không phụ thuộc CLI. Không tự tạo checkpoint thủ công khác schema.
"""


def _launcher(source_root: Path, python: Path) -> str:
    for path in (source_root, python):
        if any(char in str(path) for char in ('"', '%', '\r', '\n')):
            raise ValueError(f"Path cannot be represented safely in CMD: {path}")
    return ("@echo off\r\nsetlocal DisableDelayedExpansion\r\n"
            f'set "PYTHONPATH={source_root}"\r\n'
            f'"{python}" -m adf.cli %*\r\n'
            "exit /b %errorlevel%\r\n")


def install_skills(source_root: Path, target_repo: Path, agent: str = "codex",
                   external_skills: tuple[str, ...] = (), dry_run: bool = False,
                   python: Path | None = None,
                   update_adf_skills: tuple[str, ...] = ()) -> list[dict]:
    source_root = source_root.resolve()
    target_repo = target_repo.resolve()
    if agent not in {"codex", "claude", "both"}:
        raise ValueError("Agent must be codex, claude or both")
    if not target_repo.is_dir() or not (source_root / "skills").is_dir():
        raise ValueError("Target repo or ADF skill source is missing")
    python = Path(python or sys.executable).resolve()
    if not python.is_file():
        raise ValueError(f"ADF Python interpreter is missing: {python}")
    launcher = _launcher(source_root, python)
    core = sorted(p for p in (source_root / "skills").iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())
    if not core:
        raise ValueError("No ADF skills found")
    core_names = {skill.name for skill in core}
    if any(name not in core_names for name in update_adf_skills):
        raise ValueError("--update-adf-skill accepts only bundled ADF skill names")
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
    for destination in locations:
        if destination.parent.is_symlink() or destination.is_symlink():
            raise ValueError(f"Symlinked skill destination: {destination}")
    for skill in core + external:
        if skill.is_symlink() or any(p.is_symlink() for p in skill.rglob("*")):
            raise ValueError(f"Symlinked skill source: {skill}")
    if agent in {"codex", "both"}:
        instructions = target_repo / "AGENTS.md"
        wrapper = target_repo / "adf.cmd"
        if instructions.is_symlink() or (instructions.exists() and not instructions.is_file()):
            raise ValueError(f"Invalid Codex instructions: {instructions}")
        if wrapper.is_symlink() or (wrapper.exists() and not wrapper.is_file()):
            raise ValueError(f"Invalid ADF launcher: {wrapper}")
    memory = target_repo / ".adf"
    manifest_path = memory / "installed-skills.json"
    if memory.is_symlink() or manifest_path.is_symlink():
        raise ValueError("Symlinked ADF install manifest is not supported")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    if not isinstance(manifest, dict):
        raise ValueError("Invalid ADF install manifest")
    new_manifest = manifest.copy()
    actions = []
    for destination in locations:
        for skill in core + external:
            target = destination / skill.name
            if target.is_symlink():
                raise ValueError(f"Symlinked installed skill: {target}")
            if target.exists() and skill.name in update_adf_skills and skill in core:
                if not target.is_dir() or any(p.is_symlink() for p in target.rglob("*")):
                    raise ValueError(f"Unsafe installed skill: {target}")
                key = f"{destination.parent.name}/{skill.name}"
                recorded = manifest.get(key)
                if recorded and recorded != _skill_hash(target):
                    actions.append({"skill": skill.name, "path": str(target),
                                    "status": "modified_preserved"})
                    continue
                if dry_run:
                    actions.append({"skill": skill.name, "path": str(target),
                                    "status": "would_update_with_backup"})
                    continue
                backup_root = target_repo / ".adf" / "skill-backups"
                if backup_root.is_symlink() or backup_root.parent.is_symlink():
                    raise ValueError(f"Symlinked backup directory: {backup_root}")
                backup_root.mkdir(parents=True, exist_ok=True)
                backup = backup_root / f"{skill.name}-{uuid4().hex}"
                staged = backup_root / f"{skill.name}-new-{uuid4().hex}"
                shutil.copytree(skill, staged)
                target.rename(backup)
                try:
                    staged.rename(target)
                except Exception:
                    backup.rename(target)
                    raise
                actions.append({"skill": skill.name, "path": str(target),
                                "status": "updated", "backup": str(backup)})
                new_manifest[key] = _skill_hash(target)
                continue
            status = "preserved" if target.exists() else "would_copy" if dry_run else "copied"
            if status == "copied":
                destination.mkdir(parents=True, exist_ok=True)
                shutil.copytree(skill, target)
                new_manifest[f"{destination.parent.name}/{skill.name}"] = _skill_hash(target)
            actions.append({"skill": skill.name, "path": str(target), "status": status})
    if agent in {"codex", "both"}:
        if instructions.exists():
            status = "needs_review"
        else:
            status = "would_create" if dry_run else "created"
            if not dry_run:
                instructions.write_text(CODEX_INSTRUCTIONS, encoding="utf-8")
        action = {"skill": "codex-defaults", "path": str(instructions), "status": status}
        if status == "needs_review":
            action["proposal"] = CODEX_INSTRUCTIONS
        actions.append(action)
        status = "preserved" if wrapper.exists() else "would_create" if dry_run else "created"
        if status == "created":
            wrapper.write_text(launcher, encoding="utf-8", newline="")
        actions.append({"skill": "adf-cmd", "path": str(wrapper), "status": status})
    if not dry_run and new_manifest != manifest:
        memory.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(new_manifest, indent=2, sort_keys=True) + "\n",
                                 encoding="utf-8")
    return actions
