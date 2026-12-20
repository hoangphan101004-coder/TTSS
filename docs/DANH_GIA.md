# A2 · Đánh giá chung về kết quả và giới hạn

## Kết luận từ hồ sơ hiện có

Hồ sơ GPU cho phép kiểm tra tính đầy đủ của phiên đo. Cả 21 nhóm cấu hình đều có 7 lượt chính thức và 3 lượt làm nóng. Hồ sơ CPU có thiết kế và mô tả môi trường, nhưng chưa kèm bảng thống kê của Long. Vì vậy chưa thể kết luận thiết bị nào nhanh hơn.

| Tiêu chí | CPU của Long | GPU của Hoàng |
| --- | --- | --- |
| Tài liệu thiết kế | [Phần CPU](cpu/README.md) có bốn bước PCAM | [Phần GPU](PCAM.md) có bốn bước PCAM |
| Minh chứng kiểm thử | 17 kiểm thử đạt theo ghi nhận của Long | [Nhật ký tổng hợp](evidence/tests.json) ghi 56 đạt, 0 bỏ qua |
| Số lượt đo | Chưa có bảng kết quả để kiểm tra | [147 lượt chính thức](evidence/counts.csv), không tính 63 lượt làm nóng |
| Môi trường | Intel Core i7-1255U, Python 3.13.4 | RTX 4050 Laptop, Python 3.12.10, driver 617.71 |
| Khả năng đối chiếu | Thiếu bảng số liệu đã công bố | Kiểm tra được số lượt và cờ xác nhận, không có thời gian từng lượt trong bản công khai |

## Đọc các chỉ số trong báo cáo

- **Trung vị** mô tả giá trị ở giữa sau khi sắp xếp số đo. Với bảy số đo, trung vị là giá trị thứ tư. Phải tách các lượt làm nóng trước khi tính.
- **Độ phân tán** có thể biểu diễn bằng min–max hoặc IQR = Q₃ − Q₁. Số lần chạy đạt yêu cầu chưa cho biết số đo có ổn định hay không.
- **Speedup** được định nghĩa là S = T₀/Tₚ. Hai thời gian cần cùng đơn vị, phạm vi và lượng công việc. Mốc T₀ phải được ghi rõ khi công bố kết quả.
- **Efficiency** được định nghĩa là E = S/p khi p biểu diễn số đơn vị xử lý có ý nghĩa trong phép so sánh. Số work-item OpenCL không tương đương số lõi vật lý. Không suy ra hiệu suất GPU từ con số này.

Hai máy khác nhau về phần cứng và môi trường. Ngay cả khi có đủ số liệu, tỷ số thời gian giữa hai máy chỉ phản ánh hai hệ thống đã đo. Không thể quy toàn bộ chênh lệch cho thuật toán song song.

## Đối chiếu với yêu cầu hồ sơ

- Kho [TTSS](https://github.com/hoangphan101004-coder/TTSS) được tạo ngày 04/12/2026 theo [thông tin GitHub](https://api.github.com/repos/hoangphan101004-coder/TTSS). Muốn xác nhận điều kiện hai tuần đầu cần ngày bắt đầu đồ án của lớp.
- GPU đạt yêu cầu tối thiểu năm lần đo mỗi cấu hình trong phiên đã kiểm tra. Số cấu hình không thay thế cho số kích thước dữ liệu.
- Cần phân biệt kết quả đã đo với kế hoạch dự kiến. Bản tổng hợp công khai chưa đủ để đối chiếu độc lập trung vị, độ phân tán, hệ số tăng tốc và hiệu suất của cả nhóm.
- Báo cáo và slide được quản lý ngoài nhánh này. Việc có tài liệu trên GitHub chưa xác nhận các tệp nộp riêng đã hoàn tất.
