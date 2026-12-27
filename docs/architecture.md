# Kiến trúc và luồng xử lý

## Tổng quan logic

```mermaid
flowchart TB
    H[Developer / chủ sở hữu] --> S[Spec Kit: yêu cầu và thay đổi]
    S --> G1{Duyệt yêu cầu}
    G1 --> A[Kiến trúc, ảnh hưởng và ADR]
    A --> G2{Duyệt thiết kế và phạm vi}
    G2 --> T[Kế hoạch việc + context đã chọn]
    K[Quy tắc nghiệp vụ có phiên bản, skill, tài liệu API] --> T
    T --> C[Claude Code hoặc Codex: code và test]
    C --> V[Reviewer độc lập + kiểm tra chạy được]
    V --> G3{Developer chấp nhận bản ứng viên}
    G3 --> P[PR / CI được bảo vệ]
    P --> G4{Con người duyệt phát hành}
    G4 --> R[Người có quyền phát hành]
    V -->|Không đạt| C
    R --> L[Đề xuất bài học; chủ sở hữu review]
    L --> K
```

## Đường đi của dữ liệu

```mermaid
flowchart LR
    Q[Yêu cầu + phân loại dữ liệu] --> X{Môi trường đã được phép?}
    X -->|Public / được duyệt| CL[Agent cloud được phép]
    X -->|Internal được phép| IL[Agent nội bộ được phép]
    X -->|Restricted| LO[Môi trường local/nội bộ cô lập đã duyệt]
    X -->|Chưa rõ| STOP[Dừng và phân loại]
    CL --> F[Truy xuất đúng phạm vi]
    IL --> F
    LO --> F
    F --> D[Symbol liên quan, quy tắc đã xác nhận, chữ ký API chính xác]
    D --> W[Code + test trong workspace riêng]
```

CLI mẫu chỉ cho dữ liệu `restricted` đi qua route local. Tổ chức phải phê duyệt riêng môi trường nội bộ xử lý dữ liệu này. MCP chạy trên máy local không làm cho model cloud trở thành model local.

## Nguồn thông tin có thẩm quyền

- Spec đã duyệt xác định hành vi cần quan sát; tài liệu kiến trúc và ADR ghi các quyết định.
- Source thực tế, API contract có phiên bản và test chạy được là bằng chứng của hành vi hiện tại. Khi chúng mâu thuẫn, developer quyết định cách xử lý.
- Archify/Mermaid giúp giải thích, không tự cưỡng chế dependency.
- Quy tắc dependency và test tích hợp/contract phát hiện một số sai lệch; không phát hiện lỗi không đồng nghĩa với đúng hoàn toàn.

## Bàn giao

```mermaid
sequenceDiagram
    participant H as Developer
    participant C as Agent triển khai
    participant V as Reviewer độc lập
    participant CI as CI được bảo vệ
    H->>C: Spec, phạm vi và kế hoạch đã duyệt
    C->>C: Triển khai và chạy test liên quan
    C->>V: Base SHA, diff, tiêu chí nghiệm thu, bằng chứng
    V-->>H: Phát hiện, cách tái hiện và rủi ro
    H->>C: Duyệt cách sửa hoặc quay lại kế hoạch
    H->>CI: Gửi bản ứng viên bằng danh tính con người
    CI-->>H: Gate bắt buộc trên đúng bản ứng viên
    H->>H: Duyệt merge/phát hành bằng quyền riêng
```

## Cách developer xem một thay đổi

Đi theo liên kết từ bối cảnh hệ thống → thành phần → trình tự chạy → biến đổi dữ liệu → đường dẫn/symbol trong code → test/rủi ro. Chỉ tạo sơ đồ trước/sau khi phần thay đổi cần giải thích. Đánh dấu rõ quan hệ chưa xác minh. Với Archify, lưu JSON nguồn và HTML đã validate từ model có phiên bản.
