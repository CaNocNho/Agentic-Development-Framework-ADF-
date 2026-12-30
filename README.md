# Agentic Development Framework (ADF) — Bản khởi đầu 0.2

ADF là khung làm việc cá nhân cho Claude Code và Codex, ưu tiên Windows và không phụ thuộc ngôn ngữ lập trình. ADF giúp làm rõ yêu cầu, giữ ngữ cảnh theo từng repo, giới hạn phạm vi sửa đổi và lưu bằng chứng kiểm tra. Các kiểm tra cục bộ không cấp quyền phát hành.

## Bắt đầu nhanh với VS Code và Codex (CMD)

Đọc [hướng dẫn từng bước](docs/LOCAL_INTEGRATIONS.md) để cài ADF và gắn skill vào một repo khác bằng CMD. Sau đó mở Codex UI trong VS Code và mô tả yêu cầu; với việc đọc repo hoặc chạy app local, **không cần file `.adf/tasks`**. Skill `adf-repo` có thể xử lý trực tiếp từ README và source. Nếu muốn lưu checkpoint cho một tác vụ dài hơn, dùng lệnh tùy chọn:

```bat
adf start --root . --id TASK-001 --request "Mô tả việc cần làm"
```

Lệnh này tạo bản ghi trong `.adf/` của repo đang mở. Nó chưa mở agent. Nếu muốn **tạo tác vụ mới và mở Codex CLI trong một lệnh**, thêm `--run` và khai báo route. `TASK-001` và `TASK-002` dưới đây là hai ví dụ thay thế nhau vì ID đã tạo không được ghi đè. Chỉ dùng ví dụ cloud sau nếu **toàn bộ nội dung agent có thể đọc trong repo** đã được bạn phân loại là public:

```bat
adf start --root . --id TASK-002 --request "Tạo MVP" --classification public --run --route cloud
```

Với model cục bộ đã cấu hình cho Codex, dùng `--run --route local --local-provider ollama` hoặc `lmstudio`. `adf start` tự tìm Codex CLI trước, rồi Claude Code CLI. Phiên `--run` mở trong terminal; nó không tự tạo cuộc trò chuyện trong khung chat của VS Code.

## Thành phần đã có

- CLI Python dùng thư viện chuẩn: tạo tác vụ, tìm memory, ghi lỗi quan sát được, tạo gói context giới hạn dung lượng và chạy các kiểm tra đã cấu hình.
- Skill ADF có thể cài vào từng repo; skill bên thứ ba nằm trong `third_party/skills/` và chỉ được cài khi bạn chọn.
- `adf-graphify` tra cứu graph mã nguồn cục bộ theo nhu cầu; ba skill định dạng Obsidian là tùy chọn. Xem [hướng dẫn tích hợp](docs/LOCAL_INTEGRATIONS.md#graphify-và-obsidian-tùy-chọn).
- Khi bạn yêu cầu sơ đồ hàm, `adf.cmd graph-build --root . --graphify-bin <graphify.exe> --obsidian` lập chỉ mục code ở máy local, xuất tạm trong `.adf/` rồi đồng bộ note sang vault chung. Graphify runtime cần cài riêng; chỉ tải source repo chưa làm lệnh có thể chạy.
- MVP chọn skill: Codex khảo sát file liên quan ở chế độ chỉ đọc, nêu tối đa 3 skill và kế hoạch rồi chờ bạn duyệt một lần cho mỗi prompt. `adf.cmd skill-catalog`/`skill-read` lấy skill từ kho ADF; `find-files`/`find-text`/`excerpt` truy vấn ngữ cảnh giới hạn thay cho script tự viết. Xem [bài nghiệm thu](docs/SKILL_ROUTING_MVP.md). Khi được yêu cầu Graphify, ADF đồng bộ note sinh tự động vào vault chung `D:\vinhvn\AI-Knowledge\Agent-Knowledge\`, giữ note viết tay.
- Template cho thay đổi, ADR, bàn giao và bằng chứng; ví dụ CI và benchmark tình huống tổng hợp.
- Năm nguồn công cụ được mô tả trong [bản đồ tích hợp](docs/LOCAL_INTEGRATIONS.md): Agent Skills, Archify, Mermaid, Serena và Spec Kit. ADF không tự cài hoặc chạy các công cụ đó.

## Kiểm tra bản ADF

Yêu cầu Python 3.10 trở lên và Git cho các tác vụ sửa code. Archify, Mermaid, Serena và Spec Kit có yêu cầu môi trường riêng trong hướng dẫn tích hợp. Chạy các lệnh sau trong CMD tại thư mục ADF; nếu dùng `.venv` của ADF, kích hoạt bằng `call .venv\Scripts\activate.bat` trước khi gọi `adf`:

```bat
py -3 -m unittest discover -s tests -v
py -3 benchmarks/run_examples.py
py -3 -m adf.cli --help
adf install-skills --source-root D:\vinhvn\gitspace\adf_starter --target-repo C:\duong-dan\repo-thu --agent codex --dry-run
```

Xem kết quả `--dry-run` trước khi chạy lại lệnh cài skill mà không có tham số đó. Installer giữ nguyên skill đã có, tạo `AGENTS.md` ngắn nếu repo chưa có và tạo `adf.cmd` để gọi CLI từ CMD của repo đích. Nếu đã có `AGENTS.md`, installer trả phần ADF cần ghép để bạn duyệt, không ghi đè quy tắc hiện có. Mở phiên Codex UI mới sau khi cài; Codex sẽ đọc README và chọn skill khi bạn gửi yêu cầu đầu tiên. Việc nhỏ không cần task trong `.adf/`.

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
