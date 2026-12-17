# Đặc tả chương trình CPU của Long

## 1. Mục tiêu

Xây dựng chương trình tìm kiếm từ điển: tính SHA-256 của từng ứng viên
và so sánh với hash mục tiêu.

Triển khai hai phiên bản:
- CPU tuần tự.
- CPU song song bằng nhiều tiến trình.

Hai phiên bản phải trả cùng kết quả khi dùng cùng dữ liệu và chế độ.
Nếu nhiều ứng viên khớp, trả về chỉ số nhỏ nhất.
Chỉ số bắt đầu từ 0.

Chỉ sử dụng dữ liệu tổng hợp phục vụ học tập và thực nghiệm.

## 2. Dữ liệu đầu vào

### 2.1. Từ điển

- File sử dụng UTF-8 không BOM.
- Mỗi dòng chứa đúng một chuỗi JSON.
- Sau khi giải mã JSON, chuyển chuỗi thành bytes theo ASCII.
- Mỗi ứng viên dài từ 0 đến 55 byte.
- Chấp nhận chuỗi rỗng, khoảng trắng và byte NUL.
- Giữ nguyên thứ tự và các ứng viên trùng nhau.
- Không dùng strip() để thay đổi nội dung ứng viên.
- File rỗng tương ứng danh sách có 0 ứng viên.

Ví dụ file hợp lệ:

```jsonl
"cat"
"abc"
" a "
""
"\u0000"
"abc"
```

Dòng chứa `""` là một ứng viên rỗng hợp lệ.
Dòng hoàn toàn trống không phải một chuỗi JSON và bị từ chối.

Từ chối:
- JSON sai cú pháp.
- Giá trị JSON không phải chuỗi, ví dụ số, null hoặc mảng.
- Ký tự ngoài ASCII.
- Ứng viên dài hơn 55 byte.
- Nội dung file không đúng UTF-8 hoặc có BOM.

Giới hạn 55 byte là quy ước của dự án, không phải giới hạn chung
của thuật toán SHA-256.

### 2.2. Hash mục tiêu

- Mỗi lần tìm kiếm sử dụng một hash mục tiêu.
- Khi nhập dạng văn bản, target phải có đúng 64 ký tự hex.
- Chấp nhận các ký tự 0–9, a–f và A–F.
- Không chấp nhận khoảng trắng hoặc tiền tố 0x.
- Chuyển target thành 32 byte trước khi so sánh.
- So sánh với kết quả hashlib.sha256(candidate).digest().

### 2.3. Kiểm tra trước khi tìm kiếm

Kiểm tra toàn bộ dữ liệu đầu vào trước khi tìm kiếm.

Nếu có dữ liệu sai ở cuối danh sách, vẫn phải báo lỗi,
kể cả khi một ứng viên ở đầu danh sách có thể khớp target.

Không được trả kết quả tìm kiếm thành công khi đầu vào không hợp lệ.

## 3. Kết quả đầu ra dự kiến

Mỗi lần tìm kiếm trả về các trường:

- found: true nếu có ứng viên khớp, ngược lại là false.
- first_index: chỉ số nhỏ nhất khớp; null nếu không tìm thấy.
- candidate_count: tổng số ứng viên hợp lệ.
- processed_count: số ứng viên thực sự được băm trong bước tìm kiếm.
- engine: serial hoặc process.
- mode: full hoặc early.
- workers: số worker cấu hình; bản serial ghi 1.
- search_ms: thời gian tìm kiếm, tính bằng mili giây.

Trong Python, trường hợp không tìm thấy có thể dùng None.
Khi xuất JSON, None được biểu diễn thành null.

Việc kiểm tra tính hợp lệ của ứng viên không được tính vào
processed_count. Mỗi vị trí trong danh sách được tính riêng,
kể cả khi các vị trí chứa chuỗi giống nhau.

## 4. Chế độ tìm kiếm

### 4.1. Full: quét hết

- Băm toàn bộ N ứng viên.
- Không dừng khi vừa tìm thấy kết quả.
- Giữ lại chỉ số khớp nhỏ nhất.
- processed_count luôn bằng candidate_count khi chạy thành công.

Chế độ này được dùng trước để so sánh hiệu năng trên cùng
số lượng ứng viên cần xử lý.

### 4.2. Early: dừng theo lô

- Chia danh sách thành các lô liên tiếp theo thứ tự ban đầu.
- Xử lý hết mọi ứng viên trong lô hiện tại.
- Nếu lô có kết quả khớp, lấy chỉ số nhỏ nhất rồi dừng.
- Chỉ chuyển sang lô tiếp theo nếu lô hiện tại không có kết quả.
- Không gửi trước các lô phía sau.
- processed_count bao gồm toàn bộ ứng viên của các lô đã xử lý.

Bản serial và process phải dùng cùng batch_size khi đối chiếu
processed_count.

batch_size là số ứng viên tối đa trong một lô tìm kiếm.
chunk_size là số ứng viên tối đa của một tác vụ giao cho worker.

workers, batch_size và chunk_size phải là số nguyên dương
khi được sử dụng.

## 5. Quy tắc cho phiên bản nhiều tiến trình

- Dùng ProcessPoolExecutor theo kế hoạch CPU.
- Chia dữ liệu thành các đoạn liên tiếp.
- Giữ thông tin vị trí bắt đầu của từng đoạn.
- Không bỏ sót hoặc xử lý trùng vị trí khi chia đoạn.
- Xử lý đúng khi N không chia hết cho số worker.
- Xử lý được khi N nhỏ hơn số worker.
- Worker trả kết quả cục bộ và số ứng viên đã xét.
- Tiến trình chính gộp kết quả bằng chỉ số nhỏ nhất toàn cục.
- Không chọn kết quả chỉ vì một worker trả về sớm hơn.
- Đóng pool sau khi sử dụng và báo lỗi nếu worker thất bại.

Hàm worker đặt ở mức module.
Điểm chạy chính được bảo vệ bằng:

```python
if __name__ == "__main__":
    ...
```

## 6. Quy ước đo thời gian

- Dùng perf_counter_ns để đo thời gian thực trôi qua.
- search_ms bắt đầu sau khi dữ liệu và target đã được kiểm tra.
- Với bản process dùng pool có sẵn, search_ms gồm chia/gửi tác vụ,
  xử lý, nhận và gộp kết quả.
- Phải chờ toàn bộ công việc cần thiết hoàn thành trước khi dừng đo.
- Không lấy tổng thời gian các worker thay cho thời gian toàn công việc.

Khi thực nghiệm, đo thêm thời gian tổng và ghi rõ phạm vi.
Tách nhóm đo có tạo/đóng pool với nhóm dùng pool có sẵn.
Không trộn hai phạm vi này khi tính speedup.

Full và early được đo, tổng hợp riêng.

## 7. Ví dụ và kết quả mong đợi

Từ điển:

```jsonl
"cat"
"abc"
"abc"
"dog"
```

Target là SHA-256 của chuỗi ASCII "abc".

### Trường hợp full

- found: true.
- first_index: 1.
- candidate_count: 4.
- processed_count: 4.

### Trường hợp early, batch_size = 2

Lô đầu chứa các vị trí 0 và 1.
Xử lý hết lô đầu, phát hiện kết quả rồi dừng.

- found: true.
- first_index: 1.
- candidate_count: 4.
- processed_count: 2.

### Trường hợp không tìm thấy

Với target đã xác nhận không khớp bất kỳ ứng viên nào:

- found: false.
- first_index: null.
- candidate_count: 4.
- processed_count: 4 ở cả full và early.

### Trường hợp từ điển rỗng

Với target hợp lệ:

- found: false.
- first_index: null.
- candidate_count: 0.
- processed_count: 0.

## 8. Đối chiếu với mã hiện có của nhóm

Các file đã đọc:

- src/data.py: đọc JSONL, chuyển ASCII và kiểm tra target hex.
- src/models.py: kiểm tra ứng viên bytes, ASCII, tối đa 55 byte.
- src/reference.py: bản tuần tự nhỏ dùng làm đáp án đối chiếu.

find_first_reference trả chỉ số khớp đầu tiên hoặc None.
Hàm kiểm tra toàn bộ ứng viên trước khi tìm kiếm,
nhưng dừng băm ngay khi gặp ứng viên khớp.

Dùng hàm này để đối chiếu first_index.
Không dùng nó làm chuẩn processed_count của chế độ early theo lô,
và không coi nó là chương trình benchmark CPU hoàn chỉnh.

Các trường đầu ra và quy tắc thực nghiệm trong tài liệu này
là thiết kế cho phần CPU cần triển khai và thống nhất với nhóm.

## 9. Tiêu chí hoàn thành

- Đầu vào hợp lệ và không hợp lệ được xử lý đúng.
- Hai phiên bản trả cùng first_index.
- Hai phiên bản trả cùng processed_count khi cùng chế độ
  và cùng batch_size trong chế độ early.
- Kiểm thử đạt trước khi đo hiệu năng.
- Số liệu thực nghiệm được đo thật và truy vết được về mã nguồn,
  dữ liệu cùng cấu hình chạy.

### Phạm vi đo của CLI hiện tại

- search_ms đo thời gian gọi hàm tìm kiếm, sau khi đã đọc
  và kiểm tra toàn bộ dữ liệu cùng target.
- Với engine process, thời gian này bao gồm tạo pool,
  gửi tác vụ, xử lý, nhận/gộp kết quả và đóng pool.
- Với đầu vào rỗng, hàm process trả ngay, không tạo pool.
- end_to_end_ms tính từ trước kiểm tra target và đọc file
  đến khi hàm tìm kiếm hoàn tất.
- end_to_end_ms không gồm phân tích tham số dòng lệnh
  và xuất JSON.
- CLI xuất timing_scope để mô tả phạm vi đo.
- Hiện chưa triển khai phép đo dùng pool có sẵn.