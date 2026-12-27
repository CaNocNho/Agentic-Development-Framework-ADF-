# Tích hợp ADF vào repo khác: VS Code + Codex

Hướng dẫn này dành cho Windows/PowerShell. Giữ ADF ở `D:\vinhvn\gitspace\adf_starter`; không cần chép toàn bộ năm repo công cụ vào repo sản phẩm. Ví dụ dùng `D:\vinhvn\gitspace\webapp-demo` làm repo đích; thay đường dẫn này bằng repo của bạn.

## 1. Kiểm tra công cụ

Mở terminal PowerShell trong VS Code và chạy:

```powershell
git --version
py -3 --version
codex --version
```

ADF cần Python 3.10 trở lên. Nếu `codex` chưa được nhận diện, cài hoặc cấu hình Codex CLI rồi mở lại terminal. Extension Codex trong VS Code và lệnh Codex CLI là hai cách vào khác nhau; `adf start --run` gọi **CLI trong terminal**.

Các công cụ liên quan được giữ ở repo riêng:

| Công cụ | Nguồn cục bộ đã kiểm tra | Dùng khi nào |
| --- | --- | --- |
| Agent Skills | `agentskills-main` | Chuẩn định dạng và cách nạp skill theo nhu cầu |
| Archify | `Archify-main` | Tạo sơ đồ kiến trúc HTML có đối chiếu source |
| Mermaid | `mermaid-develop` | Sơ đồ trong Markdown; repo này là thư viện, không phải `mermaid-cli` |
| Serena | `serena-2.1.0` | Tìm symbol/ngữ nghĩa trong codebase lớn sau khi cấu hình MCP |
| Spec Kit | `spec-kit-1.5.1` | Làm rõ yêu cầu, lập spec và kế hoạch |

Spec Kit 1.5.1 và Serena 2.1.0 cần Python 3.11 trở lên. Cây Mermaid đã kiểm tra cần Node 22.12 trở lên và pnpm 12.26. Kiểm tra yêu cầu của bản Archify trước khi chạy CLI Node của nó. ADF không tự cài các công cụ trên.

## 2. Cài lệnh `adf` từ repo ADF

Trong terminal, chuyển tới repo ADF rồi cài package vào môi trường Python bạn đã chọn:

```powershell
Set-Location D:\vinhvn\gitspace\adf_starter
py -3 -m pip install -e .
adf --help
```

Nếu môi trường Python không cho cài package, vẫn có thể chạy từ thư mục ADF bằng `py -3 -m adf.cli --help`. Lệnh `adf` chỉ có sẵn sau khi cài package thành công và terminal nhận được đường dẫn script Python.

## 3. Mở repo đích trong VS Code và chuẩn bị Git

Dùng **File → Open Folder** chọn repo đích. Mở terminal của VS Code tại root repo và chạy:

```powershell
git status --short --branch
git rev-parse HEAD
```

Ghi lại thay đổi có sẵn trước khi cho agent làm việc. Tạo nhánh riêng cho tác vụ bằng quy trình Git của bạn. Nếu repo chưa dùng Git, hãy thiết lập Git và baseline trước khi triển khai thay đổi.

## 4. Cài skill ADF vào repo đích

Chạy lệnh sau từ thư mục ADF; `-TargetRepo` trỏ tới repo sản phẩm:

```powershell
Set-Location D:\vinhvn\gitspace\adf_starter
.\Install-Skills.ps1 -TargetRepo D:\vinhvn\gitspace\webapp-demo -Agent codex -WhatIf
.\Install-Skills.ps1 -TargetRepo D:\vinhvn\gitspace\webapp-demo -Agent codex
```

Lệnh cài tạo các thư mục skill trong `.agents/skills/` của repo đích; nó giữ nguyên skill đã có. Chỉ chạy lệnh thứ hai sau khi xem kết quả `-WhatIf`. Nếu muốn dùng thêm Claude Code, chọn `-Agent both`; các skill tương ứng được chép vào `.claude/skills/`.

Skill bên thứ ba chỉ được cài khi chỉ rõ tên, ví dụ:

```powershell
.\Install-Skills.ps1 -TargetRepo D:\vinhvn\gitspace\webapp-demo -Agent codex -ExternalSkills @('ponytail','context-optimization') -WhatIf
```

Xem [danh mục skill](../third_party/README.md) để chọn đúng nhu cầu. Không nạp cả bộ 40 skill cho mọi tác vụ. Installer không ghi đè `AGENTS.md` hoặc cấu hình Codex của repo đích. Nếu repo cần quy tắc ADF, ghép các quy tắc thích hợp từ `AGENTS.md` của ADF vào file hướng dẫn hiện có sau khi review; tránh thay thế file của dự án.

## 5. Tạo tác vụ hoặc tạo và mở Codex ngay

Trở lại terminal tại root repo đích:

```powershell
Set-Location D:\vinhvn\gitspace\webapp-demo
adf start --root . --id TASK-001 --request "Mô tả rõ việc cần làm"
```

Lệnh này tạo `.adf/index.json` và `.adf/tasks/TASK-001.json`, mặc định `classification=restricted` và `status=intake`; nó chưa mở agent. Hãy dùng cách này khi bạn muốn tự xem và làm rõ bản ghi trước.

Nếu muốn **tạo một tác vụ mới và mở Codex trong cùng lệnh**, đồng thời repo và nội dung tác vụ thực sự được phép gửi tới model cloud, dùng:

```powershell
adf start --root . --id TASK-002 --request "Tạo MVP đã mô tả" --classification public --run --route cloud
```

`--route cloud` bị chặn với dữ liệu `internal` hoặc `restricted`. Việc đánh dấu `public` là xác nhận của bạn; ADF không quét toàn repo để chứng minh không có dữ liệu nhạy cảm. Với model cục bộ đã được cấu hình cho Codex, dùng `--run --route local --local-provider ollama` hoặc `lmstudio`. ADF không tự cài model hay nhà cung cấp local.

Mỗi lần `adf start` cần **ID chưa dùng**; CLI hiện không có lệnh mở lại cùng ID. Vì vậy `TASK-001` và `TASK-002` ở trên là hai ví dụ thay thế nhau, không phải hai bước liên tiếp của một tác vụ.

### Nếu dùng khung chat Codex của VS Code

Sau bước 4, mở khung Codex trong VS Code tại repo đích và bắt đầu phiên mới. Với tác vụ đã tạo ở cách thứ nhất, bạn có thể yêu cầu:

```text
Đọc .adf/tasks/TASK-001.json. Dùng $adf-context để lấy đúng ngữ cảnh,
sau đó thực hiện yêu cầu theo skill ADF phù hợp. Ghi file dự kiến sửa
trước khi code, chạy test và cập nhật checkpoint. Không commit/push/deploy.
```

Codex hỗ trợ gọi skill đã cài bằng tiền tố `$` ([hướng dẫn kiểm thử skill của OpenAI](https://developers.openai.com/blog/eval-skills)). Cách dùng khung chat này **không đi qua rào kiểm tra `--route` của ADF CLI**; chỉ mở repo trong môi trường/model được phép xử lý dữ liệu của repo đó.

Trong phiên Codex, agent đọc bản ghi tác vụ, xác định tiêu chí nghiệm thu và file dự kiến sửa, tự chọn chi tiết nhỏ, rồi code và test. Các quyết định lớn về kiến trúc, dữ liệu, auth, dependency hoặc phạm vi cần bạn quyết định. Agent không tự commit, push hoặc deploy.

## 6. Xem memory và bàn giao

```powershell
adf memory-search --root . --query "MVP"
adf error-add --root . --id ERR-001 --symptom "Mô tả lỗi agent" --evidence "Đường dẫn test hoặc log đã kiểm tra"
```

Memory nằm trong `.adf/` của **repo đích**. `memory-search` chỉ trả về ID, trạng thái và bước tiếp theo để tránh nạp toàn bộ lịch sử vào context. Bản ghi lỗi có trạng thái `observed`; nó chưa trở thành quy tắc được xác minh. Tự quyết định có đưa `.adf/` vào Git hay giữ cục bộ sau khi kiểm tra dữ liệu trong đó. ADF starter bỏ qua `.adf/` bằng `.gitignore` của chính nó; installer không sửa `.gitignore` của repo đích.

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

Trước khi chạy `extract`, xác định đường dẫn được phép và loại trừ bí mật/dữ liệu production. `--code-only` bỏ qua tài liệu, PDF và media; `GRAPHIFY_BACKEND=none` ngăn tự chọn API key cloud. Kết quả nằm trong `.adf/graphify-out/` của repo. Lệnh `extract` tạo `graph.json`; nếu cần báo cáo cộng đồng, làm theo lệnh `cluster-only` mà Graphify in ra sau khi lập chỉ mục. Graph là chỉ mục tái tạo được, không thay thế spec, source hay memory đã duyệt. Graphify là dependency tùy chọn; nếu chưa cài, dùng `rg`/LSP. Lệnh trên chưa phải bằng chứng tiết kiệm token; cần đo trên cùng tập câu hỏi trước khi kết luận. Xem [nguồn và phiên bản pin](../third_party/README.md).

Ba skill Obsidian chỉ về **định dạng file** (`obsidian-markdown`, `obsidian-bases`, `json-canvas`) có thể cài riêng bằng CMD, từ thư mục ADF:

```bat
xcopy /E /I third_party\skills\obsidian-markdown D:\duong-dan-repo\.agents\skills\obsidian-markdown
xcopy /E /I third_party\skills\obsidian-bases D:\duong-dan-repo\.agents\skills\obsidian-bases
xcopy /E /I third_party\skills\json-canvas D:\duong-dan-repo\.agents\skills\json-canvas
```

Thay `D:\duong-dan-repo` bằng đường dẫn thật và chỉ sao chép skill cần dùng. Nếu repo đã có skill cùng tên, xem diff trước khi cập nhật; `xcopy` có thể hỏi ghi đè. Các skill định dạng không tự mở Obsidian hay đọc vault. Chỉ tạo note trong vault được bạn chỉ định; không tự đồng bộ/xuất bản hay xem toàn bộ vault làm memory. Memory chuẩn của ADF vẫn là `.adf/`.

## 7. Review kết quả trước khi giao code

Trong repo đích, xem `git status`, `git diff`, các test agent đã chạy và file ngoài phạm vi. Dùng `adf verify` chỉ khi đã có manifest thay đổi dựa trên [template](../templates/change.json) và policy kiểm tra do bạn quản lý; `profiles/policy.demo.json` chỉ là ví dụ chặn gate còn thiếu. Bằng chứng cục bộ chưa thay thế CI, review độc lập hoặc quyền quyết định phát hành của bạn.
