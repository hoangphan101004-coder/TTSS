# Đặc tả bài toán

## Phát biểu

Cho từ điển ứng viên `D = (c_0, c_1, …, c_{N-1})` và một mã băm đích `t`, tìm

```
i* = min { i : SHA256(c_i) = t }
```

Nếu không ứng viên nào khớp thì báo "không tìm thấy".

Chọn chỉ số **nhỏ nhất** để kết quả là duy nhất và tất định, kể cả khi có nhiều
ứng viên trùng mã băm.

## Định dạng dữ liệu

- Đầu vào là tệp **JSONL**: mỗi dòng là một chuỗi JSON, ví dụ `"abc"` hoặc `"a\u0041b"`.
- Ứng viên là chuỗi **ASCII**, độ dài **0–55 byte**. Giới hạn 55 byte để mỗi phép
  băm gọn trong **đúng một khối 512 bit** (55 byte dữ liệu + 1 byte đệm `0x80` +
  8 byte độ dài = 64 byte), tránh vòng lặp nhiều khối và giữ tải đồng đều giữa các ứng viên.
- Mã đích `t` là chuỗi **64 ký tự hex** (256 bit).

Trình nạp hỗ trợ các chuỗi thoát JSON `\" \\ \/ \b \f \n \r \t` và `\uXXXX`
(ứng viên ASCII nên chỉ lấy byte thấp của mã điểm). Dòng rỗng bị bỏ qua; dòng sai
định dạng hoặc ứng viên dài quá 55 byte làm chương trình dừng với thông báo lỗi.

## Biểu diễn trong bộ nhớ (CSR)

Để tránh cấp phát lẻ cho từng chuỗi, mọi byte ứng viên được nối liền vào một mảng
`payload` duy nhất; hai mảng chỉ mục cho biết mỗi ứng viên nằm ở đâu:

```
payload : a b x c o d e …        (mọi byte nối liền)
offsets : [0, 2, 3, …]           offsets[i] = vị trí bắt đầu ứng viên i
lengths : [2, 1, 4, …]           lengths[i] = độ dài ứng viên i
```

Ứng viên `i` = (con trỏ `payload + offsets[i]`, độ dài `lengths[i]`). Cách này cho
truy cập liên tục, thân thiện với bộ nhớ đệm và không có con trỏ phân mảnh — quan
trọng khi nhiều luồng cùng đọc.

## Hai chế độ tìm

- **full:** băm hết `N` ứng viên rồi lấy chỉ số nhỏ nhất. Dùng để đo hiệu năng
  (khối lượng cố định, không phụ thuộc đích nằm ở đâu).
- **early:** có thể dừng sớm khi tìm thấy. Thực tế hơn nhưng thời gian phụ thuộc
  vị trí đích, nên không dùng để so sánh tăng tốc.

Benchmark trong dự án dùng chế độ **full** với đích `absent` (không có trong từ
điển) để mọi cấu hình đều quét đủ `N` phép băm.
