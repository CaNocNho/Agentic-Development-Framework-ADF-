---
name: adf-graphify
description: Tạo hoặc tra cứu graph hàm mã nguồn cục bộ khi người dùng yêu cầu sơ đồ knowledge, Graphify hoặc vault kiến trúc Obsidian.
---
# adf-graphify

Graphify là runtime tùy chọn (`graphifyy`), không phải memory có thẩm quyền của ADF. Source checkout chưa phải lệnh `graphify` đã cài. Dùng skill này khi người dùng yêu cầu graph/sơ đồ kiến trúc hoặc tra quan hệ hàm. Không lập chỉ mục ở đầu mỗi phiên chat.

1. Đọc README và phạm vi repo; kiểm tra `.gitignore`, file code trong `data/` và đường dẫn có bí mật. Mặc định dữ liệu `restricted`. Chỉ lập chỉ mục source khi người dùng yêu cầu graph và phạm vi đã rõ. Nếu repo có graph cũ, nêu khả năng graph đã cũ trước khi dùng.
2. Tìm `graphify.exe` cục bộ bằng `where graphify` trong CMD. Nếu không có, đọc `adf.cmd` để xác định ADF source root rồi kiểm tra `<ADF root>/.adf/tools/graphify/Scripts/graphify.exe`; sau đó mới dùng đường dẫn runtime người dùng chỉ định. Đừng nhầm thư mục source `graphify-0.9.134` với executable. Bản 0.9.134 cần Python 3.11.5–3.14; nếu thiếu runtime, báo cách cài một lần và dừng bước tạo graph.
3. Từ root repo, nếu `adf.cmd graph-build --help` tồn tại, gọi `adf.cmd graph-build --root . --graphify-bin "D:\\duong-dan\\graphify.exe" --obsidian` sau khi người dùng duyệt kế hoạch. ADF ép `--code-only`, `GRAPHIFY_BACKEND=none`, tắt query log, ghi graph vào `.adf/graphify-out/`, rồi đồng bộ note do ADF quản lý vào `D:\\vinhvn\\AI-Knowledge\\Agent-Knowledge\\ADF\\<repo>\\generated`.
4. Nếu ADF CLI chưa có `graph-build`, dùng CMD trực tiếp với executable đã xác minh: `set GRAPHIFY_OUT=.adf/graphify-out`, `set GRAPHIFY_BACKEND=none`, `set GRAPHIFY_QUERY_LOG_DISABLE=1`, rồi `"D:\\duong-dan\\graphify.exe" extract . --code-only`. Khi được yêu cầu vault, gọi `"D:\\duong-dan\\graphify.exe" export obsidian --graph .adf/graphify-out/graph.json --dir .adf/architecture-vault`. Kiểm tra exit code, `graph.json` và `graph.canvas`; không báo thành công nếu file thiếu.
5. Với graph có sẵn, đặt `GRAPHIFY_OUT=.adf/graphify-out` trong CMD và gọi executable đã xác minh với `def NAME`, `callers NAME`, `importers FILE`, `tests NAME`, hoặc `query "câu hỏi" --budget 1200`. Đọc mã nguồn tại vị trí kết quả để xác minh; cạnh `INFERRED` là giả thuyết.
6. Nếu cần mở vault, dùng ứng dụng Obsidian local khi có sẵn hoặc hướng dẫn người dùng mở thư mục `.adf/architecture-vault`. Không cài plugin, sync, publish, fetch URL hoặc mở hosted MCP. Không tự nâng graph thành quy tắc lâu dài; theo `adf-knowledge` và duyệt developer.

Graphify 0.9.134 hỗ trợ `export obsidian`; đây là xuất cục bộ từ `graph.json`. Skill định dạng `obsidian-markdown`, `obsidian-bases`, `json-canvas` nằm trong `third_party/skills/` và được cài riêng khi cần chỉnh vault.

Nguồn tham khảo và phiên bản: https://github.com/Graphify-Labs/graphify, commit `64c17f0f08cccbb0ac08a538d5879ddf136c4352`. ADF không đóng gói runtime Graphify.
