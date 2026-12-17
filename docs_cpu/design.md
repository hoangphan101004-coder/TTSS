# Thiết kế chương trình CPU

## Luồng xử lý

1. Nhận đường dẫn từ điển, target và tham số chạy.
2. Đọc và kiểm tra toàn bộ dữ liệu.
3. Chọn bản tuần tự hoặc nhiều tiến trình.
4. Tìm kiếm theo chế độ full hoặc early.
5. Trả kết quả và thời gian theo đặc tả.

## Thiết kế PCAM

### P - Phân chia
Chia danh sách ứng viên thành các đoạn liên tiếp.
Giữ chỉ số bắt đầu của từng đoạn trong danh sách chung.

### C - Trao đổi
Tiến trình chính gửi đoạn ứng viên và target cho worker.
Worker trả chỉ số khớp nhỏ nhất trong đoạn và số đã xét.

### A - Gom việc
Mỗi tác vụ xử lý nhiều ứng viên.
Không tạo một tác vụ riêng cho từng ứng viên.

### M - Ánh xạ
Dùng ProcessPoolExecutor để giao các đoạn cho worker.
Thử số worker khác nhau khi thực nghiệm.

## Quy tắc gộp kết quả

- Chuyển chỉ số cục bộ thành chỉ số toàn cục.
- Chọn chỉ số nhỏ nhất trong các kết quả khớp.
- Cộng số ứng viên đã xét của các tác vụ đã hoàn thành.
- Không chọn kết quả chỉ vì worker trả về trước.

## Thứ tự triển khai

1. Chuẩn bị dữ liệu nhỏ có đáp án.
2. Viết và kiểm thử bản tuần tự full.
3. Viết và kiểm thử bản nhiều tiến trình full.
4. Bổ sung early theo lô cho cả hai phiên bản.
5. Kiểm thử đầy đủ trước khi benchmark.

## Giao diện lõi cho chế độ full

Các hàm dưới đây là giao diện dự kiến, chưa phải mã đã triển khai.

### Hàm tìm kiếm tuần tự

```python
def search_serial_full(
    candidates: list[bytes],
    target: bytes,
) -> tuple[int | None, int]:
    ...
```

Trả về:
- Chỉ số khớp nhỏ nhất trong danh sách, hoặc None.
- Số ứng viên đã băm.

Chế độ full luôn băm toàn bộ danh sách.

### Hàm worker

```python
def search_chunk_full(
    chunk: list[bytes],
    target: bytes,
) -> tuple[int | None, int]:
    ...
```

Trả về:
- Chỉ số khớp nhỏ nhất trong đoạn, hoặc None.
- Số ứng viên đã băm trong đoạn.

Worker trả chỉ số cục bộ. Tiến trình chính giữ base_index
của từng tác vụ và chuyển kết quả thành chỉ số toàn cục:

global_index = base_index + local_index

Nếu local_index là None thì bỏ qua bước cộng chỉ số.

### Hàm điều phối song song

```python
def search_process_full(
    candidates: list[bytes],
    target: bytes,
    workers: int,
    chunk_size: int,
) -> tuple[int | None, int]:
    ...
```

Nhiệm vụ:
- Chia danh sách thành các đoạn liên tiếp.
- Giao tác vụ cho worker.
- Thu kết quả và chuyển chỉ số về toàn cục.
- Lấy chỉ số khớp nhỏ nhất; cộng số ứng viên đã băm.
- Với danh sách rỗng, trả (None, 0).

### Kiểm tra và đo thời gian

- Lớp gọi phải kiểm tra toàn bộ đầu vào trước khi gọi các hàm lõi.
- Hàm lõi nhận dữ liệu đã hợp lệ.
- Phần điều phối bên ngoài bổ sung thời gian và các trường
  đầu ra theo specification.md.
- Giao diện early theo lô sẽ được bổ sung khi triển khai chế độ đó.