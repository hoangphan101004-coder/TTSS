# Kế hoạch thực nghiệm CPU

## 1. Mục tiêu

So sánh CPU tuần tự và CPU nhiều tiến trình.
Kiểm tra kết quả đúng trước khi chấp nhận số đo.

## 2. Dữ liệu

- Manifest: data_cpu/benchmark_v1/manifest.json.
- Seed: 20261206.
- Kích thước: 1.000, 100.000 và 1.000.000 ứng viên.
- Dùng đúng file và checksum ghi trong manifest.
- Đợt đầu chỉ đo chế độ full với target absent.
- Kết quả cần là (None, N) cho từng bộ dữ liệu.

## 3. Cấu hình

- CPU tuần tự.
- CPU process với 1, 2 và 4 worker.
- chunk_size: 4096.
- Giữ nguyên dữ liệu và thuật toán giữa các cấu hình.
- Bản process 1 worker không thay thế bản tuần tự;
  dùng để quan sát chi phí tạo tiến trình và truyền dữ liệu.

## 4. Phạm vi đo

- Đọc, xác minh dữ liệu và chuẩn bị target trước khi đo.
- Dùng perf_counter_ns bao quanh lời gọi hàm tìm kiếm.
- Bản process bao gồm tạo pool, gửi tác vụ, xử lý,
  nhận/gộp kết quả và đóng pool.
- Đây là phép đo có tạo/đóng pool trong mỗi lượt gọi.
- Không tính thời gian ghi CSV vào thời gian tìm kiếm.

## 5. Số lần chạy

- Mỗi cấu hình chạy 3 lượt khởi động, không đưa vào thống kê.
- Sau đó chạy 7 lượt đo chính thức.
- Các lượt khởi động không làm pool được giữ lại:
  mỗi lời gọi process vẫn tạo và đóng pool riêng.
- Đổi thứ tự cấu hình giữa các vòng đo theo seed cố định.
- Mỗi lượt đều kiểm tra đáp án và processed_count.
- Nếu có kết quả sai hoặc lỗi, ghi nhận và dừng để điều tra.

## 6. Lưu và tổng hợp

- Lưu từng lượt đo vào CSV, không chỉ lưu giá trị trung bình.
- Ghi commit SHA, checksum dữ liệu, N, engine, workers,
  chunk_size, chế độ, target, lượt chạy và thời gian.
- Ghi kết quả thực tế và trạng thái kiểm tra đúng/sai.
- Ghi riêng thông tin môi trường và cấu hình thí nghiệm.
- Tổng hợp median, min và max.
- Speedup = median tuần tự / median song song.
- Efficiency = speedup / số worker.
- Không xóa mẫu chỉ vì thời gian chạy chậm.

## 7. Điều kiện chạy

- Giữ cùng chế độ nguồn và trạng thái cắm sạc.
- Đóng các ứng dụng không cần thiết, ghi nhận ứng dụng nền.
- Không chạy đồng thời các bài benchmark khác.
- Commit mã đo trước khi chạy và ghi lại commit được sử dụng.

## 8. Giới hạn kết luận

- Chưa đo chế độ early hoặc pool có sẵn trong đợt này.
- Kết quả phụ thuộc máy, dữ liệu và cấu hình đã chọn.
- Nếu thời gian quá ngắn hoặc dao động lớn, cần xem xét
  quy mô dữ liệu và điều kiện đo trước khi kết luận.