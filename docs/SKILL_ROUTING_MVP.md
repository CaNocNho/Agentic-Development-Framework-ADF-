# MVP chọn skill và truy vấn ngữ cảnh

## Luồng cho mỗi prompt

1. Khảo sát chỉ đọc `.adf/`, `README.md`, spec và file liên quan. Dùng `adf.cmd skill-catalog` để xem metadata ngắn; chọn tối đa 3 skill ADF hoặc skill trong kho trung tâm. Dùng `adf.cmd skill-read --name TEN` để mở đúng skill đã chọn.
2. Báo tên skill, lý do, kế hoạch ngắn và file/lệnh dự kiến. Chờ người dùng duyệt một lần cho prompt hiện tại. Không sửa file hoặc chạy app trước khi duyệt.
3. Sau khi duyệt, dùng `memory-search`, `find-files`, `find-text`, `excerpt` để tìm ngữ cảnh với `--limit`/`--count`. Graphify dùng cho quan hệ hàm; khi được yêu cầu, xuất vault chung theo repo.
4. Báo kết quả, lệnh thực tế, blocker và phần chưa xác minh. Không mặc định chạy mọi skill hay đọc toàn bộ kho bên thứ ba.

Installer tạo hướng dẫn này cho repo mới. Với repo đã có `AGENTS.md`, installer chỉ trả phần đề xuất `needs_review`; người dùng cần ghép phần đó sau khi duyệt và mở phiên Codex UI mới. `adf.cmd` trong repo phải trỏ tới bản ADF chứa các lệnh discovery mới.

## Bài nghiệm thu Codex UI

| Prompt | Skill dự kiến | Dữ liệu cần tìm | Kết quả cần kiểm |
| --- | --- | --- | --- |
| Chuyển `start.ps1` sang CMD | `adf-repo`, `adf-context`, `adf-implement` | README, script khởi động, test liên quan | Kế hoạch trước khi sửa; không tự tạo task cho việc nhỏ; test CMD |
| Vẽ graph hàm và vault Obsidian | `adf-graphify` | file code liên quan, graph nếu có | Chỉ code, backend `none`; vault ở `Agent-Knowledge/ADF/<repo>/generated`; giữ note viết tay |
| Lộ trình MVP go-live | `adf-intake`, `adf-context`, khi cần `adf-release-evidence` | README, spec, gate hiện có | Kế hoạch trước; phân biệt việc đã chứng minh và blocker |

Đo cùng ba prompt trên cùng revision, model và cấu hình. Ghi số token **input context thực tế** từ runtime nếu có; ghi riêng số byte trả về của lệnh ADF. Không coi byte/4 là số token thật. Đối chiếu chất lượng bằng tiêu chí ở bảng và kiểm tra thủ công; chỉ kết luận tối ưu khi context giảm mà tiêu chí không giảm. Không có usage trace thì ghi `chưa đo`, không tuyên bố tiết kiệm token.
