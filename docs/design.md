# Thiết kế song song

## Bản tuần tự (mốc đối chiếu)

`search_serial` duyệt `i = 0 … N-1`, mỗi vòng lấy con trỏ tới ứng viên `i`, băm,
so 32 byte với đích; nếu khớp và `i < first` thì cập nhật `first`. Trả về chỉ số
khớp nhỏ nhất.

Tác nhân và tác động:

- Một luồng trên một lõi chạy hết `N` vòng, theo đúng thứ tự `i = 0, 1, 2, …`
- `payload` nằm trong RAM, mọi vòng chỉ **đọc** ⇒ không có tranh chấp.
- `first` nằm trên ngăn xếp của luồng; chỉ nó ghi ⇒ luôn giữ chỉ số nhỏ nhất.
- Mỗi vòng: băm chạy 64 vòng nén trên 8 thanh ghi 32 bit, rồi `memcmp` 32 byte.
- Thời gian ≈ `N ×` (một phép băm): đây là `T(1)` để tính tăng tốc.

## Quy trình PCAM

| Bước | Cách làm |
|---|---|
| P – Phân chia | Mỗi phép băm một ứng viên là một tác vụ ⇒ `N` tác vụ độc lập |
| C – Trao đổi | Các luồng chia sẻ bộ nhớ, cùng đọc một mảng ứng viên; không sao chép, không cần đồng bộ trong vòng lặp |
| A – Gom việc | `schedule(static)` chia `N` ứng viên thành `p` khối liên tiếp bằng nhau |
| M – Ánh xạ | OpenMP tạo `p` luồng, mỗi luồng một lõi CPU |
| Gộp kết quả | `reduction(min:first)`: mỗi luồng giữ `first` riêng, gộp bằng `min` ở cuối |

## Bản song song: fork–join chia dải chỉ số

`search_openmp`: luồng chính **fork** ra `p` luồng; `schedule(static)` cắt dải chỉ
số `[0, N)` thành `p` khối liên tiếp bằng nhau. Ví dụ `N = 12`, `p = 4`: luồng 0
giữ 0–2, luồng 1 giữ 3–5, luồng 2 giữ 6–8, luồng 3 giữ 9–11.

Mỗi luồng có bản `first` riêng (OpenMP cấp), khởi tạo `∞`. Nếu đích khớp ở `i = 7`
(trong dải luồng 2) thì chỉ `first` của luồng 2 thành 7, các luồng khác giữ `∞`.
Khi **join**, `reduction(min:first)` gộp `min(∞, ∞, 7, ∞) = 7`.

Tác nhân và tác động:

- `p` luồng, mỗi luồng một lõi, quét dải chỉ số của mình — cùng băm + `memcmp` như tuần tự.
- OpenMP cấp cho mỗi luồng bản `first` riêng ⇒ luồng chỉ ghi bản của mình.
- `payload` vẫn chia sẻ, mọi luồng chỉ đọc ⇒ song song mà không tranh chấp.
- join bằng `reduction(min:first)` ⇒ chỉ số nhỏ nhất, tất định.

## Tranh chấp dữ liệu và ba cách đồng bộ

Nếu nhiều luồng cùng ghi một biến chung thì hai luồng đọc–sửa–ghi xen kẽ, một cập
nhật bị mất, kết quả sai và đổi theo mỗi lần chạy (tranh chấp dữ liệu). OpenMP có
ba cách xử lý:

| Cách | Cơ chế | Đánh đổi |
|---|---|---|
| `critical` | Vùng găng: mỗi lần chỉ một luồng được vào | Đúng, nhưng đặt trong vòng lặp thì các luồng bị tuần tự hoá ⇒ mất phần lớn tốc độ |
| `atomic` | Một lệnh đọc–sửa–ghi nguyên tử trên phần cứng, cho một biến đơn | Nhẹ hơn `critical`, nhưng mỗi vòng vẫn tranh một ô nhớ |
| `reduction` | Mỗi luồng giữ bản riêng, gộp một lần ở cuối bằng toán tử kết hợp (`+`, `min`…) | Trong vòng lặp không đồng bộ gì ⇒ gần như song song hoàn toàn. **Chọn cho bài này** |

Biến dùng chung ở đây là `first` (chỉ số khớp nhỏ nhất). `reduction(min:first)`
cho kết quả đúng và tất định mà không phải khoá.

## `reduction(min:first)` hoạt động ra sao

- Mỗi luồng tính `first` cục bộ cho khối mình phụ trách.
- OpenMP khởi tạo `first` của mỗi luồng bằng giá trị lớn nhất `NOT_FOUND = SIZE_MAX`
  — đây là **phần tử trung hoà** của phép `min` (`min(x, +∞) = x`).
- Cuối vùng song song, OpenMP gộp tất cả bằng `min`. Vì `min` có tính kết hợp và
  giao hoán nên thứ tự gộp không đổi kết quả ⇒ luôn ra chỉ số nhỏ nhất toàn cục.

## `schedule`: chia `N` vòng lặp cho `p` luồng

- `static` (dùng ở bài này): chia trước thành `p` khối liên tiếp bằng nhau, không
  tốn điều phối lúc chạy. Tối ưu khi mọi tác vụ nặng như nhau — đúng với băm (mỗi
  ứng viên ≤ 55 byte ⇒ 1 khối, 64 vòng nén).
- `dynamic`: cắt thành nhiều khối nhỏ; luồng xong khối lại xin khối kế tiếp. Cân
  tải tốt khi tác vụ lệch nhau, nhưng mỗi lần xin khối tốn một nhịp đồng bộ.
- `guided`: như `dynamic` nhưng khối lớn ở đầu, nhỏ dần về cuối.

Vì mọi phép băm tốn gần như nhau, `static` vừa đơn giản vừa rẻ nhất.
