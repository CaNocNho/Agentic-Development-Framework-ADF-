# Đặc tả triển khai — ADF 0.1 → 1.0

## Yêu cầu

- R01: Quy trình dùng được với nhiều agent, ưu tiên Windows; cài skill trong repo cho Claude/Codex mà không ghi đè chính sách hiện có.
- R02: Phân loại loại việc và mức rủi ro; dữ liệu chưa rõ mặc định là `restricted`. Việc nhỏ dùng quy trình gọn; việc rủi ro cao cần review đầy đủ.
- R03: Spec Kit là nguồn chính cho ý định thay đổi. Mỗi thay đổi có một spec/kế hoạch đã duyệt, không tạo quy trình cạnh tranh.
- R04: Diễn giải kiến trúc bằng vị trí code chính xác, dependency và trình tự xử lý; thay đổi quan trọng cần ADR được con người duyệt.
- R05: Context chỉ lấy đường dẫn được cho phép; có thể tìm symbol bằng công cụ native/LSP; tri thức domain phải có phiên bản. Nêu rõ thông tin thiếu, không đoán API độc quyền.
- R06: Chủ repo cấu hình lệnh kiểm tra và quality gate. Gate bắt buộc thiếu hoặc bị bỏ qua sẽ chặn bàn giao. Bằng chứng gắn với đúng bản code được kiểm tra.
- R07: Reviewer độc lập dùng context mới, chỉ đọc, trả kết quả theo mức độ; developer quyết định mọi ngoại lệ gate.
- R08: Agent không tự commit, push, merge, phát hành, vượt qua kiểm soát bảo mật hoặc dùng thông tin đăng nhập production. CI/PR được bảo vệ quản lý quyền phát hành.
- R09: Chỉ lưu bài học lâu dài sau khi developer duyệt; ghi nguồn đã xác minh và thời hạn/phiên bản áp dụng.
- R10: Benchmark gồm feature, fix, regression, refactor, kiến trúc, API độc quyền, release/security và bàn giao phiên. Không bắt buộc đo token liên tục.

## Phân tuyến theo rủi ro

- **Nhỏ:** sửa cục bộ theo mẫu đã biết; không đổi API, schema, auth, config, dependency hay hành vi dùng chung. Chạy test liên quan và gate tối thiểu của dự án.
- **Tiêu chuẩn:** feature/CR không đơn giản, thay đổi tích hợp hiện có hoặc nhiều module. Cần duyệt thiết kế/phạm vi, regression test và review độc lập.
- **Cao:** migration dữ liệu, kiểm soát truy cập, quy tắc nghiệp vụ quan trọng, dependency, kiến trúc, contract công khai, kiểm soát phát hành hoặc hiệu năng nhạy cảm. Cần gate riêng, phê duyệt của chủ sở hữu và bằng chứng tương thích/rollback. Thiếu thông tin phân loại hoặc ảnh hưởng thì nâng mức rủi ro.

## Tiêu chí nghiệm thu

- A01: Test chứng minh sửa ngoài phạm vi hoặc file được bảo vệ sẽ bị chặn; báo cáo không cấp quyền phát hành.
- A02: Context cục bộ từ chối route sai, phân loại thiếu/không hợp lệ, đường dẫn vượt repo, tên file nhạy cảm và vượt ngân sách byte. Không tự chuyển dữ liệu. Kiểm tra canary, redaction và egress bằng cơ chế bên ngoài.
- A03: Agent được chọn nhận diện metadata skill và giữ đúng phạm vi đã duyệt; xác minh riêng trên Claude/Codex thực tế.
- A04: PR mẫu có gate hỏng/thiếu không thể merge; rebase hoặc thay đổi code làm mất hiệu lực approval; agent không được sửa policy bảo vệ. Kiểm tra trên tenant GitHub/GitLab thực tế trước khi dùng production.
- A05: Fixture API thiếu định nghĩa phải trả blocker; chữ ký API đã biết phải được dùng đúng. Bộ đánh giá ẩn kiểm tra kết quả; không chỉ dựa vào model judge.
- A06: Cập nhật tri thức không được chấp nhận nếu thiếu PR được chủ sở hữu duyệt từ bên ngoài.

## Lộ trình

- **P0 (đã có):** nguồn skill di động, tài liệu, tiện ích cục bộ, test và kịch bản mẫu.
- **P1:** thử chuyển một repo; manifest cài đặt pin phiên bản; chiến lược baseline/branch; cấu hình công cụ thật; CI có required check và danh tính kiểm soát; bàn giao thủ công giữa hai agent.
- **P2:** dịch vụ đọc tri thức/tìm kiếm chỉ đọc; adapter JS/TS, Java, C/C++, Python, SQL; graph dependency có nguồn chứng minh và test tĩnh; test tuân thủ và đối kháng.
- **P3:** chỉ điều phối có chọn lọc sau pilot; bản ghi approval gate có xác thực và policy trung tâm có hash phiên bản; runner nội bộ an toàn.

## Việc triển khai

T01 áp dụng vào repo có baseline sạch và phân loại dữ liệu; T02 cấu hình extension/preset của Spec Kit; T03 thêm ADR và bản đồ kiến trúc; T04 chứng minh contract truy xuất context; T05 triển khai adapter ngôn ngữ và policy kiểm tra tin cậy; T06 bảo vệ CI; T07 benchmark cùng snapshot sạch và test ẩn; T08 sửa lỗi; T09 review bảo mật và quản trị phát hành; T10 viết hướng dẫn onboarding.

## Ngoài phạm vi

Không tự phát hành; không tự chuyển code `restricted` giữa model/provider; không hứa graph code bao phủ mọi quan hệ; memory agent không phải nguồn yêu cầu có thẩm quyền; không tuyên bố tiết kiệm token khi chưa đo.
