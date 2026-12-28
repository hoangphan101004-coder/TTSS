# TTSS – Tấn công từ điển SHA-256 song song bằng C++ OpenMP

Bài A2: cho một từ điển ứng viên và một mã băm đích, tìm chỉ số nhỏ nhất của ứng
viên có `SHA-256` bằng mã đích. Bản tuần tự làm mốc; bản song song dùng **OpenMP**
(nhiều luồng chia sẻ bộ nhớ trên CPU). Mọi số liệu trong tài liệu là **kết quả đo
thật**, sinh bằng cách chạy chương trình trên máy mô tả ở [tai_lieu/environment.md](tai_lieu/environment.md);
không có số liệu hay log nào do AI bịa ra, biểu đồ vẽ từ số liệu đo (xem [AI_USAGE.md](AI_USAGE.md)).

## Bài toán

Cho từ điển `D = (c_0, …, c_{N-1})` và mã băm đích `t` (64 ký tự hex), tìm

```
i* = min { i : SHA256(c_i) = t }
```

Ứng viên là chuỗi ASCII 0–55 byte, lưu mỗi dòng một chuỗi JSON (JSONL). Chi tiết ở
[tai_lieu/specification.md](tai_lieu/specification.md).

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `src/sha256.hpp` | Cài đặt SHA-256 (FIPS 180-4) thuần C++, không phụ thuộc thư viện ngoài |
| `src/dict_attack.cpp` | Nạp dữ liệu (CSR), bản tuần tự, bản OpenMP, các chế độ `gen`/`search`/`bench` |
| `Makefile` | Biên dịch bằng `g++ -O3 -std=c++17 -fopenmp` |
| `build.ps1` | Biên dịch trên Windows (tự tìm g++, xử lý đường dẫn có dấu cách, link tĩnh) |
| `run_bench.ps1` | Chạy kiểm tra đúng + benchmark, ghi `results/raw_bench.txt` |
| `experiments/openmp_variants.cpp` | So `static`/`dynamic`/`guided`, `reduction`/`critical` và đo riêng phần đọc tệp; kết quả ở `results/openmp_variants/` |
| `results/` | Kết quả đo thật: `summary.csv`, `scaling_by_N.csv`, `raw_bench.txt` |
| `tai_lieu/` | Đặc tả, thiết kế (PCAM + reduction), môi trường, phương pháp đo, slide trình bày |
| `tai_lieu/Bao cao TTSS.pdf` | Báo cáo cuối kỳ của nhóm (bài A1 và A2); mã LaTeX, số liệu và script vẽ biểu đồ ở `tai_lieu/bao_cao/` |

## Biên dịch

Cần một trình biên dịch C++17 có OpenMP (g++/MinGW-w64, có `libgomp`).

Linux/macOS hoặc MSYS2:

```
make
```

Windows (PowerShell), tự tìm g++ và link tĩnh:

```
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

Nếu chưa có g++: `winget install BrechtSanders.WinLibs.POSIX.UCRT` (đã kiểm chứng với GCC 16.2).

## Chạy

Chương trình có ba chế độ:

```
# 1) Sinh dữ liệu thử N ứng viên, cài sẵn một ứng viên khớp ở vị trí first|middle|last|absent
dict_attack gen data.jsonl 1000000 20261206 middle
# -> in ra target_hex=<64 hex>

# 2) Tìm chỉ số khớp nhỏ nhất với số luồng cho trước
dict_attack search data.jsonl <target_hex> 8

# 3) Benchmark: 3 lượt làm nóng + 7 lượt đo, lấy trung vị, in S và E,
#    đồng thời đối chiếu chỉ số song song với bản tuần tự
dict_attack bench data.jsonl <target_hex> 1,2,4,8,16
```

Chạy lại toàn bộ phép đo và ghi ra `results/raw_bench.txt`:

```
powershell -ExecutionPolicy Bypass -File .\run_bench.ps1
```

## Thiết kế song song (tóm tắt)

- **Phân chia (P):** mỗi phép băm một ứng viên là một tác vụ độc lập ⇒ `N` tác vụ.
- **Trao đổi (C):** các luồng chia sẻ bộ nhớ, cùng đọc một mảng ứng viên; không sao chép dữ liệu.
- **Gom việc (A):** `schedule(static)` chia `N` ứng viên thành `p` khối liên tiếp bằng nhau (tải đồng đều vì mỗi phép băm nặng như nhau).
- **Ánh xạ (M):** OpenMP tạo `p` luồng, mỗi luồng một lõi CPU.
- **Gộp kết quả:** `reduction(min:first)` — mỗi luồng giữ biến `first` riêng, OpenMP gộp bằng `min` ở cuối. Kết quả **tất định**, không phụ thuộc luồng nào xong trước.

Vòng lặp song song chính:

```cpp
size_t first = NOT_FOUND;               // phần tử trung hoà của min
#pragma omp parallel for schedule(static) reduction(min:first)
for (long long i = 0; i < (long long)n; ++i)
    if (sha256::hash(c_i) == target && (size_t)i < first)
        first = (size_t)i;
```

Chi tiết (fork–join, tranh chấp dữ liệu, `critical`/`atomic`/`reduction`, `schedule`)
ở [tai_lieu/design.md](tai_lieu/design.md).

## Kết quả đo (thật)

Máy Intel Core i7-13650HX (6 lõi P + 8 lõi E, 20 luồng), Windows 11, GCC 16.2
(WinLibs MinGW-w64), `-O3 -fopenmp`. Dữ liệu `N = 1.000.000`, đích `absent` (quét
hết), đích đặt ngoài vùng đo, trung vị 7 lượt. **Chỉ số khớp của mọi cấu hình song
song đều trùng bản tuần tự trong mọi lượt.**

| Số luồng | Thời gian (ms) | S = T₁/Tₚ | E = S/p |
|---|---|---|---|
| tuần tự | 195,2 | 1,00 | — |
| 1 | 209,4 | 0,93 | 93,2 % |
| 2 | 105,8 | 1,84 | 92,2 % |
| 4 | 54,9 | 3,56 | 89,0 % |
| 6 | 47,4 | 4,12 | 68,7 % |
| 8 | 38,2 | 5,12 | 63,9 % |
| 12 | 30,7 | 6,35 | 52,9 % |
| 16 | 25,9 | 7,54 | 47,1 % |
| 20 | 23,1 | 8,45 | 42,2 % |

Theo kích thước (4 luồng): `S = 1,21 (N=10³) → 3,29 (10⁵) → 3,53 (10⁶)`. Với `N`
nhỏ, phần tính chỉ ~0,2 ms nên chi phí tạo luồng chiếm tỉ lệ lớn.

Nhận xét: `E` cao (~90 %) tới 4 luồng rồi giảm. i7-13650HX chỉ có 6 lõi hiệu năng
(P); các luồng vượt quá 6 chạy trên lõi tiết kiệm (E) hoặc chia lõi nên mỗi luồng
thêm vào đóng góp ít dần. Phương pháp đo ở [tai_lieu/benchmark.md](tai_lieu/benchmark.md);
số thô ở [results/raw_bench.txt](results/raw_bench.txt).

## Tính đúng đắn

- SHA-256 tự cài khớp `hashlib` của Python ở mọi độ dài 0–55 byte, kể cả các biên
  đệm 54/55/56/63/64 byte (so khớp bằng cách nhân đôi đúng logic đệm rồi đối chiếu).
- Mỗi lượt benchmark đối chiếu chỉ số khớp của bản song song với bản tuần tự.
- Dữ liệu có seed cố định và mã băm đích in kèm ⇒ lặp lại được.
