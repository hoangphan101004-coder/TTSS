# Phương pháp đo và kết quả

## Cách đo

- Chế độ **full**, đích **absent** (không có trong từ điển) ⇒ mọi cấu hình quét đủ
  `N` phép băm, khối lượng cố định.
- Mỗi cấu hình: **3 lượt làm nóng + 7 lượt đo**, lấy **trung vị** của 7 lượt.
- Chỉ đo thời gian tìm kiếm; đọc dữ liệu nằm ngoài vùng đo.
- Tăng tốc `S(p) = T(1)/T(p)`; hiệu suất `E(p) = S(p)/p`, với `T(1)` là bản tuần tự.
- Mỗi lượt song song **đối chiếu chỉ số khớp với bản tuần tự**; chạy `run_bench.ps1`
  để tạo lại `results/raw_bench.txt`.

## Quét số luồng (N = 1.000.000)

Bản tuần tự: 195,2 ms. (Nguồn: `results/summary.csv`.)

| Số luồng | Thời gian (ms) | S | E |
|---|---|---|---|
| 1 | 209,4 | 0,93 | 93,2 % |
| 2 | 105,8 | 1,84 | 92,2 % |
| 4 | 54,9 | 3,56 | 89,0 % |
| 6 | 47,4 | 4,12 | 68,7 % |
| 8 | 38,2 | 5,12 | 63,9 % |
| 12 | 30,7 | 6,35 | 52,9 % |
| 16 | 25,9 | 7,54 | 47,1 % |
| 20 | 23,1 | 8,45 | 42,2 % |

- `S` vượt 1 ngay từ 2 luồng và đạt 8,45 ở 20 luồng (195 ms → 23 ms).
- `E` cao (~90 %) tới 4 luồng rồi giảm: i7-13650HX chỉ có 6 lõi hiệu năng (P); các
  luồng vượt quá 6 chạy trên lõi tiết kiệm (E) hoặc chia lõi nên đóng góp ít dần.

## Tăng tốc theo kích thước N (4 luồng)

(Nguồn: `results/scaling_by_N.csv`.)

| N | Tuần tự (ms) | 4 luồng (ms) | S |
|---|---|---|---|
| 10³ | 0,192 | 0,159 | 1,21 |
| 10⁵ | 19,50 | 5,92 | 3,29 |
| 10⁶ | 195,7 | 55,4 | 3,53 |

Với `N` nhỏ, phần tính chỉ ~0,2 ms nên chi phí tạo/điều phối luồng chiếm tỉ lệ
lớn, `S` thấp. `N` càng lớn thì phần song song càng lấn át chi phí cố định.

## Tính đúng (từ `results/raw_bench.txt`)

Đích cài sẵn ở các vị trí first/middle/last và trường hợp absent đều cho đúng kết
quả (chỉ số 0, 50000, 99999, và "không tìm thấy") với cả 1 luồng lẫn 8 luồng. Ở
mọi kích thước `N` và mọi số luồng, chỉ số khớp song song đều trùng bản tuần tự.
