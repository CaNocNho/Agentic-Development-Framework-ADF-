# Tích hợp ADF vào repo khác bằng CMD, VS Code và Codex

Ví dụ dùng ADF ở `D:\vinhvn\gitspace\adf_starter` và repo đích ở `D:\vinhvn\gitspace\cam_am_ai_mvp_v3`. Thay đường dẫn repo đích khi áp dụng cho dự án khác. Trong VS Code, chọn **Terminal → Select Default Profile → Command Prompt**, rồi mở terminal mới. Mọi lệnh trong hướng dẫn này dùng CMD.

## 1. Kiểm tra công cụ

```bat
git --version
py -3 --version
codex --version
```

ADF cần Python 3.10 trở lên. Nếu `codex` chưa được nhận diện, kiểm tra Codex CLI và mở terminal mới. Extension Codex trong VS Code và Codex CLI là hai giao diện khác nhau; `adf start --run` mở CLI trong terminal.

## 2. Cài CLI ADF một lần

```bat
cd /d D:\vinhvn\gitspace\adf_starter
call .venv\Scripts\activate.bat
python -m pip install -e .
adf --help
```

Ví dụ trên dùng `.venv` đã có trong repo ADF. Nếu môi trường của bạn ở nơi khác, thay đường dẫn `activate.bat`. Cài editable giữ đường dẫn tới repo ADF; sau khi cập nhật code CLI, lệnh `adf` dùng bản code hiện tại. Lệnh `adf` chỉ có trong CMD đã kích hoạt môi trường đó. Khi mở CMD mới trong VS Code, chạy lại `call D:\vinhvn\gitspace\adf_starter\.venv\Scripts\activate.bat`, hoặc gọi trực tiếp `D:\vinhvn\gitspace\adf_starter\.venv\Scripts\adf.exe`.

## 3. Cài skill vào repo đích

Trong cùng CMD đã kích hoạt `.venv`, đầu tiên xem trước các file sẽ được chép, sau đó chạy lệnh cài thực tế:

```bat
adf install-skills --source-root D:\vinhvn\gitspace\adf_starter --target-repo D:\vinhvn\gitspace\cam_am_ai_mvp_v3 --agent codex --dry-run
adf install-skills --source-root D:\vinhvn\gitspace\adf_starter --target-repo D:\vinhvn\gitspace\cam_am_ai_mvp_v3 --agent codex
```

Skill ADF được chép vào `.agents\skills\` của repo đích. Installer tạo `AGENTS.md` ngắn nếu chưa có để Codex tự áp dụng ADF trong chat; nếu repo đã có `AGENTS.md`, installer **không sửa file đó** mà trả phần đề xuất `needs_review` để bạn ghép sau khi xem. Installer cũng tạo `adf.cmd` ở root repo để gọi CLI ADF bằng Python của ADF ngay trong CMD, không phụ thuộc PATH của terminal. Các skill đã tồn tại được giữ nguyên. Để chọn thêm skill bên thứ ba, lặp tham số `--external-skill`, ví dụ `--external-skill ponytail --external-skill context-optimization`. Xem [danh mục skill](../third_party/README.md) để chọn đúng nhu cầu.

Khi ADF đổi skill đã cài, xem trước với `--dry-run --update-adf-skill adf-graphify`, rồi chạy lại không có `--dry-run`. Installer sao lưu nguyên thư mục skill cũ vào `.adf/skill-backups/` trước khi thay; với các bản cài đã có manifest, nếu bạn sửa skill sau lần cài trước thì trạng thái `modified_preserved` giữ nguyên file đang dùng. Bản cài cũ chưa có manifest cần xem diff/backup khi cập nhật lần đầu. Các skill khác giữ nguyên.

**Cài skill không tạo `.adf` hoặc `TASK-001`.** Với yêu cầu đọc repo/chạy app local trong Codex UI, bạn không cần tạo task. Task chỉ cần cho việc dài hoặc phải bàn giao. Đây là nguyên nhân Codex báo không tìm thấy file khi prompt cũ yêu cầu đọc `.adf/tasks/TASK-001.json` ngay sau khi cài skill.

## 4. Chat trực tiếp trong Codex UI của VS Code

Mở repo đích bằng **File → Open Folder**, sau đó mở **phiên chat Codex mới** để hướng dẫn và skill vừa cài được nhận diện. Gửi yêu cầu bằng ngôn ngữ tự nhiên, không nhắc tới tên skill hoặc file task. Ở phản hồi đầu tiên, Codex đọc README, tóm tắt repo ngắn rồi xử lý yêu cầu; nó không thể tự phát phản hồi trước khi bạn gửi tin nhắn đầu tiên.

```text
Đọc README.md và các entry point liên quan để nắm ngữ cảnh repo.
Gửi bảng tóm tắt mục tiêu, thành phần, cách chạy và điểm chưa xác minh.
Sau đó kiểm tra điều kiện chạy và chạy source trên máy local bằng CMD.
Không dùng PowerShell, không sửa code, không dùng dữ liệu thật hoặc tải nhạc.
Báo lệnh đã chạy, kết quả, địa chỉ local nếu app khởi động và blocker nếu có.
```

Skill `adf-repo` được thiết kế cho yêu cầu này: đọc repo và chạy app local mà không cần `.adf/tasks` hoặc spec. `AGENTS.md` yêu cầu Codex tự chọn skill; nếu phản hồi không đúng, kiểm tra file đó đã được tạo/ghép và mở phiên chat mới. Phiên chat của extension không đi qua rào `--route` của ADF CLI; chỉ dùng model/môi trường được phép xử lý dữ liệu repo.

Repo `cam_am_ai_mvp_v3` hiện có README nêu Python 3.14 và FFmpeg/ffprobe. Nếu thiếu runtime hoặc công cụ, Codex cần báo đúng blocker thay vì tự đoán cách cài hay tuyên bố app đã chạy.

## 5. Tùy chọn: lưu task dài hạn trong `.adf/`

Nếu muốn có checkpoint xuyên phiên cho một thay đổi dài hơn, trong CMD tại repo đích dùng một ID chưa tồn tại:

```bat
cd /d D:\vinhvn\gitspace\cam_am_ai_mvp_v3
adf.cmd start --root . --id TASK-001 --request "Mô tả việc cần làm và tiêu chí hoàn thành"
dir .adf\tasks
type .adf\tasks\TASK-001.json
```

`adf start` tạo `.adf\index.json` và `.adf\tasks\TASK-001.json`. Mặc định task được phân loại `restricted`, trạng thái `intake`; lệnh trên **không mở agent**. Một ID chỉ được tạo một lần; CLI không ghi đè task cũ. Bước này không cần cho việc tóm tắt repo hoặc chạy app local.

Nếu task yêu cầu sửa code, kiểm tra trạng thái Git trước và tạo nhánh/baseline theo quy trình dự án. Với repo chưa có `.git`, hãy thiết lập baseline trước khi triển khai code; việc tạo task/tóm tắt README không cần Git.

Nếu muốn **tạo task mới và mở Codex CLI trong cùng lệnh CMD** thay vì dùng UI, thêm `--run` với route rõ ràng. Route cloud chỉ chấp nhận task bạn xác nhận là `public`:

```bat
adf.cmd start --root . --id TASK-002 --request "Yêu cầu mới" --classification public --run --route cloud
```

ADF không tự quét repo để xác minh dữ liệu thật sự public. Với model local đã cấu hình cho Codex, dùng `--run --route local --local-provider ollama` hoặc `lmstudio`. `TASK-001` và `TASK-002` là hai ví dụ **tác vụ khác nhau**; CLI hiện chưa có lệnh mở lại cùng ID.

## 6. Memory và kiểm tra kết quả

```bat
adf memory-search --root . --query "README"
adf error-add --root . --id ERR-001 --symptom "Mô tả lỗi agent" --evidence "Đường dẫn test hoặc log đã kiểm tra"
```

Memory nằm trong `.adf\` của repo đích. `memory-search` chỉ trả về ID, trạng thái và bước tiếp theo. Bản ghi lỗi có trạng thái `observed`, chưa tự thành quy tắc lâu dài. Installer không sửa `.gitignore` của repo đích; bạn quyết định giữ memory cục bộ hoặc đưa vào Git sau khi kiểm tra dữ liệu.

Trước khi giao code, xem `git status`, `git diff`, các test thực tế và file ngoài phạm vi. `adf verify` chỉ hữu ích sau khi bạn cấu hình manifest thay đổi và policy gate tin cậy. Bằng chứng cục bộ không thay thế CI và review độc lập.
## Graphify và Obsidian (tùy chọn)

`adf-graphify` được cài cùng các skill ADF. Nó chỉ hướng dẫn truy xuất graph cục bộ, **không cài runtime** và không tự tạo graph. Trong CMD tại repo đích:

Graphify 0.9.134 yêu cầu Python `>=3.11.5,<3.15`; kiểm tra `python --version` trong môi trường sẽ cài trước. Python 3.15 chưa được bản này hỗ trợ. Cài Graphify vào một venv Python tương thích, rồi chạy:

```bat
python -m pip install graphifyy
set GRAPHIFY_OUT=.adf/graphify-out
set GRAPHIFY_BACKEND=none
set GRAPHIFY_QUERY_LOG_DISABLE=1
graphify extract . --code-only
graphify query "module nào gọi hàm xử lý đăng nhập?" --budget 1200
```

Khi bạn yêu cầu sơ đồ hàm hoặc vault kiến trúc trong Codex UI, `adf-graphify` hướng dẫn agent gọi CLI ADF từ root repo. Agent tìm runtime trong PATH, sau đó ở `<ADF root>/.adf/tools/graphify/Scripts/graphify.exe`, hoặc dùng đường dẫn bạn chỉ định. Chỉ có source checkout thì chưa đủ. Ví dụ CMD:

```bat
adf.cmd graph-build --root . --graphify-bin D:\duong-dan-venv\Scripts\graphify.exe --obsidian
```

Lệnh ép `--code-only` và backend `none`, tạo `.adf/graphify-out/graph.json`, xuất tạm `.adf/architecture-vault/` rồi đồng bộ file do ADF quản lý vào `D:\vinhvn\AI-Knowledge\Agent-Knowledge\ADF\<repo>\generated`. Note viết tay nằm ngoài thư mục `generated` được giữ nguyên; note sinh tự động đã sửa tay sẽ làm đồng bộ dừng để tránh ghi đè. Mở thư mục vault chung trong Obsidian desktop; ADF không tự cài hoặc khởi chạy Obsidian. Repo đích không cần `docs/LOCAL_INTEGRATIONS.md` để skill làm việc vì `adf-graphify/SKILL.md` có hướng dẫn đầy đủ.

Trước khi chạy `extract`, xác định đường dẫn được phép và loại trừ bí mật/dữ liệu production. `--code-only` bỏ qua tài liệu, PDF và media; `GRAPHIFY_BACKEND=none` ngăn tự chọn API key cloud. Kết quả nằm trong `.adf/graphify-out/` của repo. Lệnh `extract` tạo `graph.json`; nếu cần báo cáo cộng đồng, làm theo lệnh `cluster-only` mà Graphify in ra sau khi lập chỉ mục. Graph là chỉ mục tái tạo được, không thay thế spec, source hay memory đã duyệt. Graphify là dependency tùy chọn; nếu chưa cài, dùng `rg`/LSP. Lệnh trên chưa phải bằng chứng tiết kiệm token; cần đo trên cùng tập câu hỏi trước khi kết luận. Xem [nguồn và phiên bản pin](../third_party/README.md).

Ba skill Obsidian chỉ về **định dạng file** (`obsidian-markdown`, `obsidian-bases`, `json-canvas`) có thể cài riêng bằng CMD, từ thư mục ADF:

```bat
xcopy /E /I third_party\skills\obsidian-markdown D:\duong-dan-repo\.agents\skills\obsidian-markdown
xcopy /E /I third_party\skills\obsidian-bases D:\duong-dan-repo\.agents\skills\obsidian-bases
xcopy /E /I third_party\skills\json-canvas D:\duong-dan-repo\.agents\skills\json-canvas
```

Thay `D:\duong-dan-repo` bằng đường dẫn thật và chỉ sao chép skill cần dùng. Nếu repo đã có skill cùng tên, xem diff trước khi cập nhật; `xcopy` có thể hỏi ghi đè. Các skill định dạng không tự mở Obsidian hay đọc vault. Chỉ tạo note trong vault được bạn chỉ định; không tự đồng bộ/xuất bản hay xem toàn bộ vault làm memory. Memory chuẩn của ADF vẫn là `.adf/`.

## 7. Review kết quả trước khi giao code

## Vai trò của năm nguồn công cụ

| Nguồn đã có | Vai trò trong ADF | Trạng thái cài đặt |
| --- | --- | --- |
| `agentskills-main` | Chuẩn định dạng skill | ADF dùng chuẩn này cho `skills/` |
| `Archify-main` | Sơ đồ kiến trúc có dẫn chứng | Cài/chạy riêng khi cần sơ đồ |
| `mermaid-develop` | Cú pháp và thư viện Mermaid | Repo này không phải `mermaid-cli` |
| `serena-2.1.0` | Tìm symbol trong codebase lớn | Cấu hình MCP riêng nếu cần |
| `spec-kit-1.5.1` | Spec, làm rõ yêu cầu, kế hoạch | Cài CLI `specify` riêng nếu cần |

ADF không tự cài hoặc chạy năm nguồn trên. Spec Kit 1.5.1 và Serena 2.1.0 cần Python 3.11 trở lên; cây Mermaid đã kiểm tra cần Node 22.12 trở lên và pnpm 12.26. Kiểm tra yêu cầu Archify trước khi dùng CLI Node của nó.
