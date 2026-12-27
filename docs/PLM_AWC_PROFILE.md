# Profile doanh nghiệp tùy chọn: PLM / Teamcenter / AWC

Chỉ dùng với repo nội bộ đã được phép. Các mục dưới đây là câu hỏi để review, không phải contract API Siemens do ADF tự suy đoán.

- Ghi đúng phiên bản Teamcenter/AWC và phiên bản tùy biến tại dự án.
- Đối chiếu method dịch vụ, namespace, schema tham số và hành vi lỗi/partial error với SDK hoặc ví dụ OOTB tại chỗ. Nếu thiếu, hỏi developer về nguồn có thẩm quyền.
- Lập bản đồ UI View/ViewModel, JS service, command/anchor/placement, data provider, SOA/ITK, object model, preference/config và đường đi tới DB/báo cáo khi liên quan.
- Truy vết từ sự kiện người dùng → action → service → response/lỗi → cập nhật state → refresh UI. Bao gồm cả biến thể không bị ảnh hưởng và quyền truy cập.
- Ghi mẫu domain cục bộ kèm đường dẫn/symbol/dòng và phiên bản; chỉ dùng knowledge MCP dạng chỉ đọc sau khi được duyệt. Không gửi dữ liệu nghiệp vụ PLM, token, URL máy chủ hoặc code khách hàng tới cloud chưa được phép.
- Trường hợp test: lấy/reset cấu hình cột, thiếu field/object type, refresh theo nhóm xe, luồng lỗi/quyền, biến thể hợp lệ/không hợp lệ. Hành vi kỳ vọng chính xác phải lấy từ spec. Ghi cách mock và bằng chứng khi không có SDK.
- Bất biến ví dụ cho báo cáo commonality: cộng tử số và mẫu số có trọng số trước khi chia; xác định hành vi khi mẫu số bằng 0 và ý nghĩa của biến thể ALL. Xác nhận lại trong repo hiện tại, không dựa vào hội thoại trước.
- Dùng dependency-cruiser hỗ trợ JS/AMD khi phù hợp; liên kết động của AWC cần parser manifest riêng và test runtime/contract. Schema SOA, header ITK và SQL lineage có thể cần adapter cục bộ; language server không tự suy ra quan hệ nghiệp vụ.
