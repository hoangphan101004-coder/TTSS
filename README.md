# TTSS – Phần CPU

Phần CPU của bài tập tính toán song song đọc dữ liệu JSONL, kiểm tra đầu vào và cung cấp kết quả tuần tự để đối chiếu tính đúng đắn. .

## Môi trường kiểm thử

| Thành phần | Cấu hình |
|---|---|
| Hệ điều hành | Windows |
| Công cụ | VS Code, PowerShell, Git |
| Python | 3.13, sử dụng môi trường ảo |
| CPU | Intel Core i7-1255U, 10 nhân, 12 bộ xử lý logic |
| RAM | 16 GB DDR4 |

## Quá trình kiểm thử

1. Kiểm tra phiên bản Python và môi trường ảo trong terminal của VS Code. Môi trường sử dụng Python 3.13.
2. Kiểm tra chức năng đọc dữ liệu JSONL, xử lý đầu vào không hợp lệ bằng `InputError` và các hàm tham chiếu tuần tự. Lần chạy đầu ghi nhận 8/8 bài kiểm thử đạt.
3. Chạy lại bộ kiểm thử sau khi bổ sung các thành phần của dự án. Lần chạy cuối ghi nhận **14/14 bài kiểm thử đạt**.

## Kết quả CSV

| Trường | Ý nghĩa |
|---|---|
| `commit_sha` | Phiên bản mã nguồn dùng cho lần chạy |
| `dataset`, `input_sha256` | Tên bộ dữ liệu và mã kiểm tra của tệp đầu vào |
| `search_ms` | Thời gian tìm kiếm, tính bằng mili giây |
| `correct` | Kết quả đối chiếu với giá trị mong đợi |
| `error` | Lỗi ghi nhận trong lần chạy, nếu có |

## Tái tạo biểu đồ

Dữ liệu kết quả đã được chuẩn bị ở định dạng CSV..
