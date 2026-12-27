"""Install selected ADF skills into a target repository without overwriting files."""
from pathlib import Path
import re
import shutil
import sys


CODEX_INSTRUCTIONS = """# ADF trong Codex UI

- Ở phản hồi đầu tiên của mỗi phiên chat, đọc `README.md` nếu có, tóm tắt repo trong tối đa 5 gạch đầu dòng rồi xử lý yêu cầu hiện tại. Không quét toàn repo khi chưa cần.
- Tự chọn skill phù hợp trong `.agents/skills/` theo yêu cầu; người dùng không cần gọi `/adf-start` hoặc biết tên skill. Chỉ đọc nội dung skill được chọn.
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
                   python: Path | None = None) -> list[dict]:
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
    actions = []
    for destination in locations:
        for skill in core + external:
            target = destination / skill.name
            if target.is_symlink():
                raise ValueError(f"Symlinked installed skill: {target}")
            status = "preserved" if target.exists() else "would_copy" if dry_run else "copied"
            if status == "copied":
                destination.mkdir(parents=True, exist_ok=True)
                shutil.copytree(skill, target)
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
    return actions
