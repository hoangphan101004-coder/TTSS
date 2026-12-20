# Kiểm chứng hồ sơ GPU

## Kiểm thử mã ngày 06/12/2026

[Nhật ký tổng hợp](tests.json) ghi nhận 56 kiểm thử đạt, 0 lỗi, 0 thất bại và 0 bỏ qua. Phạm vi là bản xuất từ Git chỉ gồm mã, cấu hình và kiểm thử. Đây là kết quả được lưu từ đợt kiểm thử trước.

## Phiên thực nghiệm ngày 13/12/2026

Nguồn là thư mục cục bộ `results/run-20261213-193944` của Hoàng. Commit được ghi nhận là `8e90a37`. Máy sử dụng Windows 11, NVIDIA GeForce RTX 4050 Laptop GPU, driver 617.71, OpenCL C 1.2, Python 3.12.10 và NumPy 2.3.5.

| Loại lượt | Số cấu hình | Lượt mỗi cấu hình | Tổng | Được ghi nhận đúng |
| --- | ---: | ---: | ---: | ---: |
| Làm nóng | 21 | 3 | 63 | 63 |
| Đo chính thức | 21 | 7 | 147 | 147 |

Đối chiếu [số lượt](counts.csv) với [thông tin phiên](session.json) cho thấy cả 21 cấu hình trong bảng tổng hợp đều có đủ bảy lượt đo. Mỗi dòng dữ liệu gốc ghi trạng thái kiểm chứng thành công. Không cộng số kiểm thử phần mềm vào số lần đo.

Thời gian toàn trình trong phiên này không bao gồm khởi tạo phiên. Bộ đếm tài nguyên được theo dõi về 0 khi đóng. Chỉ số này không bao quát mọi cấp phát bên trong trình điều khiển.

Các mã SHA-256 trong session.json nhận diện bản gốc lưu cục bộ. Bản công bố chỉ chứa số liệu kiểm chứng tổng hợp, không đủ để tính lại trung vị, độ phân tán hoặc kiểm tra độc lập từng kết quả.
