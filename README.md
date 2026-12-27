# Agentic Development Framework (ADF) — Bản khởi đầu 0.2

ADF là khung làm việc cá nhân cho Claude Code và Codex, ưu tiên Windows và không phụ thuộc ngôn ngữ lập trình. ADF giúp làm rõ yêu cầu, giữ ngữ cảnh theo từng repo, giới hạn phạm vi sửa đổi và lưu bằng chứng kiểm tra. Các kiểm tra cục bộ không cấp quyền phát hành.

## Bắt đầu nhanh với VS Code và Codex

Đọc [hướng dẫn từng bước](docs/LOCAL_INTEGRATIONS.md) để cài ADF, gắn skill vào một repo khác và chạy tác vụ trong terminal của VS Code. Lệnh tối thiểu sau khi cài ADF:

```powershell
adf start --root . --id TASK-001 --request "Mô tả việc cần làm"
```

Lệnh này tạo bản ghi trong `.adf/` của repo đang mở. Nó chưa mở agent. Nếu muốn **tạo tác vụ mới và mở Codex CLI trong một lệnh**, thêm `--run` và khai báo route. `TASK-001` và `TASK-002` dưới đây là hai ví dụ thay thế nhau vì ID đã tạo không được ghi đè. Chỉ dùng ví dụ cloud sau nếu **toàn bộ nội dung agent có thể đọc trong repo** đã được bạn phân loại là public:

```powershell
adf start --root . --id TASK-002 --request "Tạo MVP" --classification public --run --route cloud
```

Với model cục bộ đã cấu hình cho Codex, dùng `--run --route local --local-provider ollama` hoặc `lmstudio`. `adf start` tự tìm Codex CLI trước, rồi Claude Code CLI. Phiên `--run` mở trong terminal; nó không tự tạo cuộc trò chuyện trong khung chat của VS Code.

## Thành phần đã có

- CLI Python dùng thư viện chuẩn: tạo tác vụ, tìm memory, ghi lỗi quan sát được, tạo gói context giới hạn dung lượng và chạy các kiểm tra đã cấu hình.
- Skill ADF có thể cài vào từng repo; skill bên thứ ba nằm trong `third_party/skills/` và chỉ được cài khi bạn chọn.
- `adf-graphify` tra cứu graph mã nguồn cục bộ theo nhu cầu; ba skill định dạng Obsidian là tùy chọn. Xem [hướng dẫn tích hợp](docs/LOCAL_INTEGRATIONS.md#graphify-và-obsidian-tùy-chọn).
- Template cho thay đổi, ADR, bàn giao và bằng chứng; ví dụ CI và benchmark tình huống tổng hợp.
- Năm nguồn công cụ được mô tả trong [bản đồ tích hợp](docs/LOCAL_INTEGRATIONS.md): Agent Skills, Archify, Mermaid, Serena và Spec Kit. ADF không tự cài hoặc chạy các công cụ đó.

## Kiểm tra bản ADF

Yêu cầu Git, PowerShell và Python 3.10 trở lên. Archify, Mermaid, Serena và Spec Kit có yêu cầu môi trường riêng trong hướng dẫn tích hợp.

```powershell
py -3 -m unittest discover -s tests -v
py -3 benchmarks/run_examples.py
py -3 -m adf.cli --help
.\Install-Skills.ps1 -TargetRepo C:\duong-dan\repo-thu -Agent codex -WhatIf
```

Xem kết quả `-WhatIf` trước khi chạy lại lệnh cài skill mà không có tham số đó. Script giữ nguyên skill đã tồn tại và không sửa cấu hình agent. Nếu repo đích có `AGENTS.md` hoặc `CLAUDE.md`, hãy ghép quy tắc cần thiết bằng tay.

## Quy trình

1. Phân loại dữ liệu và rủi ro; xác định trạng thái Git ban đầu và nhánh làm việc.
2. Làm rõ yêu cầu bằng Spec Kit hoặc quy trình sửa lỗi; xác nhận tiêu chí nghiệm thu.
3. Xem code và ảnh hưởng liên quan; dùng Archify/Mermaid khi sơ đồ giúp ích; ghi ADR cho quyết định quan trọng.
4. Lập kế hoạch, chọn đúng skill, triển khai code và test trong phạm vi đã xác nhận.
5. Chạy regression test và các kiểm tra bắt buộc; nhờ người review độc lập kiểm tra diff.
6. Developer quyết định commit, push, merge và phát hành. CI kiểm tra đúng commit và lưu phương án rollback.
7. Đề xuất bài học có bằng chứng; chỉ lưu thành quy tắc lâu dài sau khi developer duyệt.

## Giới hạn cần biết

`adf context` chỉ giới hạn **byte UTF-8 của các file được chọn**, không đo token và không tự phát hiện mọi bí mật. Xem toàn bộ đầu ra trước khi gửi ra ngoài. `adf verify` chạy lệnh từ cấu hình được tin cậy, không phải sandbox bảo mật; báo cáo cục bộ không thay thế CI được bảo vệ hay phê duyệt phát hành. Profile `profiles/policy.demo.json` chặn các kiểm tra bắt buộc còn thiếu theo mặc định. Hãy cấu hình lệnh test và gate thật cho từng repo trước khi dùng kết quả để bàn giao.
