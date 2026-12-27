# Tích hợp CI (công thức mẫu, chưa phải pipeline phát hành)

Giữ runner/policy gate đáng tin cậy trong repo được bảo vệ do chủ sở hữu quản lý hoặc trong image đã duyệt. Pin action bằng commit SHA đầy đủ và base image bằng digest. Không chạy code PR chưa tin cậy với bí mật production. Chỉ cấp quyền đọc source, không cấp token ghi; cô lập runner và cache của PR. Thay đổi CI, hướng dẫn agent, quy tắc scanner, build pipeline và cấu hình approval cần review theo CODEOWNERS/policy được bảo vệ. Không dùng `pull_request_target` kèm bí mật hoặc runner có quyền cao để chạy code PR chưa tin cậy. Báo cáo CI phải nêu đúng commit, phiên bản cấu hình, độ mới của cơ sở dữ liệu scanner và artifact. Thiếu báo cáo bắt buộc thì chặn merge.

## GitHub

Bật required status checks trên nhánh được bảo vệ và yêu cầu code owner là con người duyệt; không cho agent bypass, không push trực tiếp lên main, bỏ hiệu lực approval cũ sau thay đổi. Với `pull_request`, chạy build/test trên runner ít quyền, dùng setup/checkout action đã được duyệt và pin phiên bản, rồi chạy gate đáng tin cậy. Sau merge, build lại hoặc xác minh artifact đã ký; phát hành cần con người duyệt trong môi trường được bảo vệ. Starter này không có workflow tự phát hành.

## GitLab

Dùng merge request pipeline, protected branch, điều kiện pipeline thành công, quy tắc người duyệt và protected environment (tùy gói GitLab). Với MR, dùng template/include được quản lý tập trung, pin ref và runner ít quyền. Agent không có credentials production. Tách build từ nhánh/tag bảo vệ khỏi bước deploy đã duyệt. Xác nhận gate trên commit mới nhất, không dùng pipeline đã cũ.

## Môi trường nội bộ

Khi có yêu cầu review, chạy runner tin cậy trên đúng SHA; lấy policy bảo vệ theo phiên bản; kiểm tra báo cáo test, scan và artifact; lưu approval riêng. Chỉ người vận hành được đào tạo mới có danh tính quyền cao.

## Ví dụ adapter lệnh gate

- Lint/build/unit/integration/E2E: lệnh riêng của dự án, có timeout và exit code khác 0 khi lỗi.
- Kiến trúc: dependency-cruiser cho quy tắc JS/TS; ArchUnit cho Java; parser riêng cho cấu hình AWC và SOA độc quyền.
- SAST: rule Semgrep cục bộ đã duyệt cùng ngưỡng fail, hoặc SonarQube quality gate.
- Bí mật: Gitleaks CLI có redaction; xem cả lịch sử thay đổi và nội dung. Không upload kết quả chưa che thông tin.
- Dependency/license: Trivy hoặc công cụ đã duyệt, cơ sở dữ liệu lỗ hổng pin phiên bản và allowlist license thực; tạo SBOM trong CI tin cậy.
- Hiệu năng: benchmark có phiên bản và ngưỡng đã thống nhất, chạy trên phần cứng có kiểm soát.
- Phát hành: provenance artifact đã ký/xác minh, approval được bảo vệ và rollback đã test.

Cài scanner không đồng nghĩa rủi ro biến mất. Thử mỗi công cụ với lỗi mẫu an toàn; xác nhận nó trả exit code lỗi và không âm thầm bỏ qua file bắt buộc.
