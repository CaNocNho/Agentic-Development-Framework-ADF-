# Snapshot skill bên thứ ba đã kiểm tra

Các thư mục này là snapshot nguồn; nội dung `SKILL.md` được giữ nguyên. `adf install-skills` mặc định chỉ cài skill ADF; thêm `--external-skill` để chọn skill bên thứ ba. License có trong `licenses/` và từng thư mục skill. Kiểm tra lại nguồn trước khi cập nhật snapshot. File hook đi kèm không hoạt động nếu chưa được runtime đăng ký; installer này không đăng ký hook, plugin hay MCP server.

| Tên cài đặt | Commit nguồn | Vai trò và giới hạn |
| --- | --- | --- |
| prompt-master | `b9f82f6173b93bc6a2663c131262aa49150ca045` | Chỉ dùng khi viết/cải tiến prompt; skill lớn, nạp theo nhu cầu |
| founder-* (11 skill) | `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d` | Cố vấn kinh doanh/startup, không phải bộ chọn skill chung |
| i-have-adhd | `658a9d0ff51e087300d864d8fa3569426337f997` | Định dạng câu trả lời tùy chọn; không cài hook plugin |
| ponytail | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | Thay đổi code nhỏ nhưng đầy đủ; vẫn theo phạm vi tác vụ |
| unslop | `86c7e48a902b3ebab404a79489efdf16ae068773` | Chỉnh UI; có script nhưng không tự chạy; giữ ghi công CC BY 4.0 |
| self-improvement | `e7a90d99bf728bd500468830aeab3940259c9399` | Ghi lỗi và phản hồi; ADF vẫn yêu cầu developer duyệt trước khi nâng thành tri thức lâu dài |
| Context Engineering (24 skill) | `0129d834c3f03effb7567ab54560ab67c5aa4048` | Kỹ thuật memory, nén context, truy xuất, đánh giá; cài từng skill cần dùng |
| obsidian-markdown, obsidian-bases, json-canvas | `43d0e1faa2c671b07264cfd5e2406d6f5745eba5` | Chỉ mô tả định dạng note/Bases/Canvas; cài tùy chọn, không cần Obsidian chạy |

URL nguồn theo thứ tự trong bảng:

- https://github.com/nidhinjs/prompt-master
- https://github.com/Jakeschincariol/founder-skill
- https://github.com/ayghri/i-have-adhd
- https://github.com/DietrichGebert/ponytail
- https://github.com/heydamir/unslop
- https://github.com/pskoett/pskoett-ai-skills/tree/main/skills/self-improvement
- https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering
- https://github.com/obsidianmd/obsidian-skills

Graphify được tích hợp qua skill ADF `adf-graphify`, pin nguồn `64c17f0f08cccbb0ac08a538d5879ddf136c4352` tại https://github.com/Graphify-Labs/graphify. Không sao chép runtime Graphify; cần cài `graphifyy` riêng nếu muốn lập chỉ mục. Skill gốc của Graphify có workflow shell, backend LLM và chức năng cloud; ADF dùng adapter cục bộ để phù hợp chính sách dữ liệu và CMD. License nguồn lưu ở `licenses/graphify.LICENSE`.

Chỉ snapshot ba skill Obsidian về **định dạng**. `obsidian-cli`, `obsidian-headless`, `defuddle`, `knap` chưa tích hợp vì cần ứng dụng, mạng, đồng bộ/xuất bản hoặc dependency bổ sung. Nội dung vault chỉ đọc khi người dùng chỉ định; không tự nhập vào `.adf/` hoặc gửi cho model. License lưu ở `licenses/obsidian-skills.LICENSE`.

Theo yêu cầu developer, snapshot `napkin` và `mem-search` cũ đã được thay thế. `self-improvement` thường ghi vào `.learnings/`; trong ADF, bản ghi lỗi ở `.adf/` vẫn là nơi ghi nhận chuẩn. Không để skill bên thứ ba tự nâng quan sát thành `AGENTS.md`, policy hoặc quy tắc lâu dài khác. Bộ Context Engineering giúp thiết kế/gỡ lỗi hệ thống agent, nhưng tự nó không phải cơ sở dữ liệu memory xuyên phiên.

`awesome-design-md` là bộ tài liệu `DESIGN.md` phân tích phong cách thương hiệu, không phải skill. Nguồn: https://github.com/voltagent/awesome-design-md. Chọn hướng giao diện cho từng sản phẩm một cách có chủ đích; không mặc định sao chép nhận diện của thương hiệu khác.
