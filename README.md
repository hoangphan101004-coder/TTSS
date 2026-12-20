# A2 · Nghiên cứu tấn công từ điển trên dữ liệu tổng hợp

**Lập trình tính toán song song · Phan Huy Hoàng · Phần GPU**

Nhánh này ghi nhận phần GPU của bài riêng A2. Mục tiêu của tài liệu là trình bày cách thiết kế một bài toán song song, kiểm tra tính đúng và diễn giải phạm vi của số liệu đã thu thập. Dữ liệu thực nghiệm do nhóm tạo cho mục đích học tập.

## Đọc hồ sơ

1. [Thiết kế PCAM](docs/PCAM.md) giải thích phân chia, trao đổi, gom việc và ánh xạ.
2. [Kiểm thử và thực nghiệm](docs/evidence/README.md) phân biệt kết quả kiểm thử phần mềm với các lần đo.
3. [Đóng góp của Hoàng](CONTRIBUTIONS.md) ghi nhận phạm vi công việc và thời điểm thực hiện.
4. [Nguồn và giấy phép](THIRD_PARTY_NOTICES.md) liệt kê tài liệu tham khảo cùng các thư viện.

## Kết quả kiểm chứng

Bộ kiểm thử ngày 06/12 ghi nhận **56 kiểm thử đạt**. Phiên ngày 13/12 ghi nhận **147 lượt đo chính thức** trên 21 cấu hình, cùng 63 lượt làm nóng. Mỗi cấu hình có bảy lượt chính thức. Toàn bộ 210 dòng đều có cờ xác nhận đúng trong nhật ký.

Có thể đối chiếu phép đếm bằng [bảng CSV](docs/evidence/counts.csv) và [thông tin phiên JSON](docs/evidence/session.json). Với mỗi loại lượt, nhân số cấu hình với số lượt mỗi cấu hình, rồi so tổng hai loại với trường `completed_runs`. Các số đếm cho biết mức độ đầy đủ của phiên đo. Chúng không cho biết GPU nhanh hơn CPU bao nhiêu.

## Phạm vi đánh giá

Kết quả CPU của Long thuộc nhánh khác. Chưa đưa ra kết luận chung về speedup hay efficiency giữa hai thiết bị. Tài liệu bổ sung giữ nguyên commit mã nguồn ban đầu `8e90a37`.
