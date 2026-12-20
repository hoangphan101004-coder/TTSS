# Đóng góp cho bài tính tích vô hướng

Phan Huy Hoàng phụ trách toàn bộ phần A1. Phạm vi gồm thiết kế PCAM, chương trình tuần tự, OpenMP, OpenCL, kiểm thử, đo đạc và phân tích. Phân công CPU ban đầu cho Long đã được hủy. Tài liệu này chỉ mô tả A1.

Hoàng lựa chọn công nghệ, quyết định phạm vi thử nghiệm và quản lý việc công bố mã nguồn. Codex hỗ trợ thiết kế, soạn mã, chạy kiểm thử, xử lý số liệu và biên soạn tài liệu. Hoàng chịu trách nhiệm kiểm tra và bảo vệ bài làm.

## Lịch sử mã ngày 20/12/2026

| Commit | Phần việc |
| --- | --- |
| eb41dc6 | Phép tích vô hướng và cộng theo cây trên GPU |
| 45735ab | C++ tuần tự, OpenMP và kiểm tra số luồng thực tế |
| c874198 | Đo thời gian, kiểm chứng và tính hiệu suất |
| 9ffaa7d | Tổng hợp kết quả và vẽ biểu đồ |

Các commit được chia theo chức năng sau khi đo. Phiên [official20](A1_v2/results/official20/) ghi nhận commit nền 8e90a37. Mã băm trong `source_manifest.json` phản ánh các tệp ở thời điểm chạy. Tệp trình bày `src/report.py` đã được chỉnh sửa sau đó.
