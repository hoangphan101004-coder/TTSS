# Phân công và minh chứng đóng góp A2

## Phan Huy Hoàng · Phần GPU

Hoàng phụ trách phần GPU của đề tài, gồm môi trường thực nghiệm, thiết kế, mã nguồn, kiểm thử, thu thập số liệu và tổng hợp kết quả trên máy của Hoàng. Phạm vi ở đây là trách nhiệm đối với sản phẩm, không phải tuyên bố mọi dòng mã đều do cá nhân tự viết.

| Mốc | Minh chứng |
| --- | --- |
| 06/12/2026 | Commit gốc `8e90a37` tập hợp mã GPU, cấu hình và bộ kiểm thử. Nhật ký lưu 56 kiểm thử đạt. |
| 13/12/2026 | Phiên thực nghiệm trên cùng commit ghi nhận 21 cấu hình và 147 lượt đo sau khi loại phần làm nóng. |
| Bổ sung tài liệu | Diễn giải bốn bước PCAM, đối chiếu số lượt và lập danh mục nguồn. Các commit tài liệu được tạo sau thí nghiệm. |

## Long · Phần CPU

Theo [bản phân công do Long ghi nhận](https://github.com/hoangphan101004-coder/TTSS/blob/e0d2577a35801c5b9fa3d2eb197b52da228dec41/CONTRIBUTIONS.md), Long chuẩn bị môi trường, tìm hiểu yêu cầu, thiết kế và tích hợp phần CPU, thực hiện kiểm thử, thu thập kết quả và quản lý nhánh riêng. [Hồ sơ CPU](docs/cpu/README.md) phân biệt tài liệu đã có với kết quả chưa được xác minh độc lập.

## Cách đọc lịch sử nhóm

Hai nhánh có chung commit nền `8e90a37`. Tại thời điểm đối chiếu, phần CPU có 16 commit sau mốc này đến `e0d2577`. Các commit tài liệu của Hoàng sau `ebdfb5b` tổng hợp hồ sơ trên nhánh mặc định. Không tính lại commit chung như hai đóng góp độc lập.

Bản này tổng hợp thông tin hai thành viên đã ghi nhận. Việc biên tập hồ sơ chung không thay đổi tác giả và lịch sử của nhánh CPU.
