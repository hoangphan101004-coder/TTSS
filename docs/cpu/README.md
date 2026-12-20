# A2 · Hồ sơ CPU của Long

Phần CPU do Long phụ trách. Trang này tập hợp tài liệu công khai tại phiên bản [e0d2577](https://github.com/hoangphan101004-coder/TTSS/commit/e0d2577a35801c5b9fa3d2eb197b52da228dec41) để người đọc đối chiếu với phần GPU. Các đường dẫn được cố định theo commit để nội dung tham chiếu không thay đổi khi nhánh tiếp tục phát triển.

## Tài liệu đã có

| Nội dung | Minh chứng |
| --- | --- |
| Môi trường của Long | [Intel Core i7-1255U, RAM 16 GB, Python 3.13.4 64 bit, NumPy 2.3.5](https://github.com/hoangphan101004-coder/TTSS/blob/e0d2577a35801c5b9fa3d2eb197b52da228dec41/docs_cpu/environment.md) |
| Thiết kế | [Tài liệu PCAM gồm phân chia, trao đổi, gom việc và ánh xạ](https://github.com/hoangphan101004-coder/TTSS/blob/e0d2577a35801c5b9fa3d2eb197b52da228dec41/docs_cpu/design.md) |
| Phân công | [Nội dung Long tự ghi nhận](https://github.com/hoangphan101004-coder/TTSS/blob/e0d2577a35801c5b9fa3d2eb197b52da228dec41/CONTRIBUTIONS.md) |
| Nguồn ngoài | [Tài liệu tham khảo và giấy phép](https://github.com/hoangphan101004-coder/TTSS/blob/e0d2577a35801c5b9fa3d2eb197b52da228dec41/docs_cpu/references.md) |

## Trạng thái kiểm chứng

Long ghi nhận 17 kiểm thử đạt và đã tạo bảng tổng hợp cùng ba biểu đồ. Ở phiên bản đã đối chiếu, nhánh CPU chưa kèm các tệp kết quả đó. Con số 17 là thông tin do thành viên cung cấp. Không cộng với số kiểm thử GPU để công bố một tổng chung đã xác minh.

Để kiểm tra phần thống kê, chỉ cần bản tổng hợp đã loại dữ liệu nhạy cảm, trong đó ghi số lần đo, đơn vị, trung vị, độ phân tán, phạm vi thời gian và phiên bản mã. Thiếu các trường này thì chưa đủ căn cứ để đối chiếu với số liệu của máy khác.

[Trở về hồ sơ A2](../../README.md) · [Đánh giá chung](../DANH_GIA.md)
