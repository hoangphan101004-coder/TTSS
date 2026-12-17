## Chuẩn bị môi trường CPU - Long

- Thời gian: 17/12/2026.
- Người sử dụng: Long.
- Công cụ: ChatGPT.
- Mục đích: tìm hiểu đề tài, lập kế hoạch và hướng dẫn cài môi trường CPU.
- Tóm tắt prompt: giải thích cho người mới; hướng dẫn từng bước,
  không thao tác thay; dùng Python 3.13 đang có trên máy.
- Kết quả tiếp nhận: tài liệu nhập môn, hướng dẫn môi trường,
  hướng dẫn Git và khung nội dung environment.md.
- Điều chỉnh: dùng Python 3.13.4 thay 3.12; điền cấu hình máy thực tế.
- Kiểm chứng: tự chạy các lệnh kiểm tra Python, thư viện CPU,
  NumPy, kiến trúc 64 bit và trạng thái Git.
- Giới hạn: chưa triển khai hoặc đo hiệu năng thuật toán CPU.
- Commit liên quan: 895956c .

## Soạn đặc tả CPU - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: giải thích mã dữ liệu hiện có và hỗ trợ viết đặc tả CPU.
- Prompt chính: giải thích data.py, models.py, reference.py;
  viết bản đặc tả đầy đủ .
- Phần tiếp nhận: bản đặc tả trong docs_cpu/specification.md.
- Kiểm chứng: đối chiếu quy tắc đầu vào và tìm kiếm tham chiếu
  với ba file mã nguồn đã đọc.
- Giới hạn: chưa triển khai hoặc kiểm thử chương trình CPU;
  thiết kế đầu ra và cách đo cần được thống nhất với nhóm.
Commit liên quan: c5bd4b0.
