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

## Đối chiếu bản trích xuất công khai

[observations.csv](observations.csv) giữ lại ba thuộc tính của từng dòng gốc gồm nhóm, giai đoạn và cờ xác nhận. Mã G01–G21 được cấp theo thứ tự nhóm xuất hiện lần đầu, không biểu thị thứ hạng. Sau khi sắp xếp bản trích xuất, mỗi dòng được cấp số mới. Các trường về mục tiêu, tham số, thời gian từng lượt và định danh máy đã được loại khỏi bảng.

Từ thư mục gốc của nhánh, dùng Python 3 để kiểm tra bảng mà không cần GPU hoặc thư viện ngoài.

```powershell
python docs/evidence/check_counts.py
```

Kết quả mong đợi là `OK: 210 records agree with counts.csv and session.json`. Công cụ phát hiện số dòng bị thiếu hoặc lặp, sai nhóm, sai giai đoạn và cờ chưa xác nhận. Đây là kiểm tra tính nhất quán của hồ sơ. Nó không thực hiện lại thí nghiệm.

```mermaid
pie showData
    title Phân loại 210 dòng nhật ký GPU
    "Đo chính thức" : 147
    "Làm nóng" : 63
```

Mỗi nhóm có 7 lần đo chính thức, vượt mức tối thiểu 5 lần của đề. Nếu gộp các lượt làm nóng, số mẫu dùng tính thống kê sẽ bị ghi tăng từ 147 lên 210, tức khoảng 42,9%.
