# Tích vô hướng của hai vectơ trên CPU và GPU

**Lập trình tính toán song song · Bài chung A1 · Phan Huy Hoàng · MSSV 20227051**

Khi nào chia việc cho nhiều luồng giúp tính nhanh hơn? Nếu hai vectơ đang ở RAM, có đáng chuyển chúng sang GPU chỉ để tính một tích vô hướng? Dự án so sánh C++ tuần tự, OpenMP và OpenCL trên cùng dữ liệu. Python điều phối thí nghiệm, kiểm tra kết quả và tổng hợp thời gian. Hai bản Python tuần tự và NumPy cung cấp thêm mốc đối chiếu.

Toàn bộ mã của bài này nằm trong [A1_v2](A1_v2/). Các thư mục cùng tên ở gốc kho thuộc phần khác của dự án.

## Bài toán

Với hai vectơ cùng độ dài $N$, cần tính một số duy nhất

$$S = \sum_{i=0}^{N-1} a_i b_i.$$

Ví dụ, với `A = [1, 2, 3]` và `B = [4, 5, 6]`, kết quả là `4 + 10 + 18 = 32`. Các phép nhân độc lập nên có thể chia cho nhiều luồng. Phần cần phối hợp là cộng các kết quả mà không để nhiều luồng ghi đè cùng một biến.

## Kết quả chính

Trung vị thời gian từ khi hai mảng đã có trong RAM đến khi nhận kết quả, tính bằng **ms**. Mỗi ô OpenMP và GPU dùng cấu hình có trung vị thấp nhất trong số các cấu hình đã thử ở kích thước đó.

| Số phần tử mỗi vectơ | C++ tuần tự | OpenMP | GPU OpenCL |
| ---: | ---: | ---: | ---: |
| 10.000 | **0,0081** | 0,0153 (1 luồng) | 0,4694 |
| 1.000.000 | 0,4866 | **0,4122** (4 luồng) | 2,1133 |
| 16.000.000 | 8,3982 | **4,5919** (4 luồng) | 19,3598 |

Ở 16 triệu phần tử, OpenMP 4 luồng nhanh gấp **1,86 lần** OpenMP 1 luồng (8,5515 ms). Bản 8 luồng mất 4,6026 ms. Chênh lệch 0,0107 ms nhỏ so với khoảng tứ phân vị của hai cấu hình (0,6052 và 0,8085 ms), nên chưa đủ cơ sở kết luận 4 luồng luôn nhanh hơn 8 luồng.

GPU xử lý kernel trong 0,7199 ms với 64 nhóm, mỗi nhóm 256 work-item. Riêng việc chuyển hai mảng Float32 tổng cộng 128 MB sang GPU mất 13,6760 ms. Kết quả này áp dụng cho một lần tính từ RAM. Nếu dữ liệu đã nằm trên GPU, cần đo lại để so sánh.

**Nguồn số liệu** là phiên đo cục bộ `official20` ngày 20/12/2026 trên Windows 11, Intel Core i7-13650HX (14 nhân, 20 luồng), RAM 16 GB, NVIDIA RTX 4050 Laptop (6 GB), GCC 16.2.0, OpenCL C 1.2, Python 3.12.10 và NumPy 2.3.5. Xem [dữ liệu gốc](A1_v2/results/official20/raw.csv), [bảng tổng hợp](A1_v2/results/official20/summary.csv) và [môi trường đo](A1_v2/results/official20/environment.json).

## Thiết kế theo PCAM

| Bước | CPU với OpenMP | GPU với OpenCL |
| --- | --- | --- |
| Phân chia | Luồng t trong p luồng nhận đoạn từ ⌊tN/p⌋ đến trước ⌊(t+1)N/p⌋. | Work-item t xử lý t, t + W, t + 2W, … nhỏ hơn N, với W là tổng số work-item. |
| Trao đổi | Mỗi luồng có tổng riêng. OpenMP gộp bằng `reduction(+:total)`. | Các work-item dùng bộ nhớ cục bộ của nhóm và đồng bộ sau từng tầng cộng. |
| Gom việc | Nhân và cộng trong một lần duyệt, không lưu mảng tích. | Mỗi work-item cộng dồn trước khi nhóm thực hiện phép cộng theo cây. CPU gộp các tổng nhóm bằng `math.fsum`. |
| Ánh xạ | Thử 1, 2, 4, 8 và 14 luồng. Kiểm tra số luồng thực tế. | Thử 32, 64, 128, 256 work-item mỗi nhóm và 1, 8, 32, 64 nhóm. |

## Chạy trên Windows x64

Cần Git, PowerShell, Python 3.12 x64 và trình biên dịch C++ hỗ trợ OpenMP. Dùng MinGW-w64 có `g++.exe` trong PATH hoặc Developer PowerShell x64 của Visual Studio có `cl.exe`. Để chạy cả CPU và GPU, cần driver OpenCL hỗ trợ FP64 (`cl_khr_fp64`).

### 1. Lấy mã và cài thư viện

Nếu đã có đúng nhánh trên máy, mở PowerShell ở gốc kho và bắt đầu từ lệnh tạo môi trường Python. Nếu không có lệnh `py`, dùng đường dẫn đến Python 3.12 x64.

```powershell
git clone --branch feat/tich-vo-huong-cpu-gpu --single-branch https://github.com/hoangphan101004-coder/TTSS.git
Set-Location TTSS
py -3.12 -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install -r .\requirements.txt
Set-Location .\A1_v2
```

Các lệnh tiếp theo chạy trong `A1_v2` ở cùng phiên PowerShell. Mỗi lần đo cần một thư mục đầu ra mới.

### 2. Chọn cách chạy

**Chạy đầy đủ** trên máy có ít nhất 14 luồng logic và GPU OpenCL phù hợp. Script tự biên dịch, chạy kiểm thử, đo và phân tích. Mặc định dùng nền tảng 0 và thiết bị 0. Điều chỉnh hai chỉ số theo máy nếu cần.

```powershell
.\scripts\run_a1.ps1 -Python $py -Platform 0 -Device 0
```

**Chạy thử nhanh cả CPU và GPU** với hai mức luồng và ba bộ dữ liệu nhỏ. Dừng nếu quá trình biên dịch hoặc kiểm thử báo lỗi.

```powershell
.\scripts\build.ps1
& $py -m unittest discover -s tests -v
& $py -m src.a1_benchmark --threads 1 2 --sizes 1000 10000 100000 --repeats 5 --output results/test01
```

**Chỉ đo CPU** khi không có GPU OpenCL. Chương trình kiểm tra các trường hợp biên trước khi đo.

```powershell
.\scripts\build.ps1
& $py -m src.cpu_benchmark --threads 1 2 --sizes 1000 10000 100000 --repeats 5 --output results/cpu01
```

### 3. Đọc và kiểm tra kết quả

Lệnh chạy đầy đủ tạo thư mục `results/run_...` theo thời điểm chạy. Để phân tích dữ liệu từ lệnh chạy thử cả CPU và GPU, dùng `& $py -m src.a1_analyze --input results/test01`. Bước phân tích tạo bảng, biểu đồ và hai tệp PDF cục bộ.

| Tệp trong thư mục kết quả | Nội dung |
| --- | --- |
| `raw.csv` | Từng lượt đo, cấu hình, kết quả, sai số và thời gian |
| `environment.json` | Phần cứng, phiên bản phần mềm và tham số chạy |
| `dataset_manifest.json`, `source_manifest.json` | Mã băm để đối chiếu dữ liệu và mã thực thi |
| `summary.csv`, `summary.json` | Trung vị, min–max, IQR và các hệ số tăng tốc |
| `cpu_scaling.png`, `gpu.png` | Biểu đồ sau khi phân tích phiên đầy đủ |

## Cách đo và kiểm chứng

- Phiên đầy đủ có 3 kích thước × (3 bản đối chiếu + 5 cấu hình OpenMP + 16 cấu hình GPU) = **72 cấu hình**. Mỗi cấu hình chạy làm nóng 2 lần và đo 15 lần, tổng cộng **1.080 lượt đo**.
- Chương trình sinh hai mảng Float32 từ các số nguyên trong đoạn [−16, 16] chia cho 16. Hạt giống cho mỗi kích thước là `20227051 + N`. Tổng tham chiếu được tính bằng cách cộng các tích nguyên với bộ tích lũy Int64 rồi chia cho 256.
- Cả 1.080 lượt trong phiên tham chiếu có sai số tuyệt đối bằng 0. Với đầu vào khác, thứ tự cộng có thể làm thay đổi kết quả dấu phẩy động.
- Thời gian tổng trên GPU gồm cấp phát, truyền dữ liệu, chạy kernel, đọc và gộp kết quả, thu thập thời gian và giải phóng tài nguyên. Khởi tạo phiên, sinh dữ liệu và ghi CSV nằm ngoài khoảng đo. Lấy trung vị trực tiếp từ `total_ms`.
- Ở cùng N, hệ số tăng tốc OpenMP là `S(p) = T_OpenMP(1) / T_OpenMP(p)`. Hiệu suất theo phần trăm là `100 × S(p) / p`. Dùng thời gian tổng khi so sánh CPU với GPU.

## Đọc mã nguồn

| Thành phần | Vị trí |
| --- | --- |
| C++ tuần tự và OpenMP | [dot.cpp](A1_v2/native/dot.cpp) |
| Kernel và điều phối GPU | [a1_dot.cl](A1_v2/kernels/a1_dot.cl) · [a1_dot.py](A1_v2/src/a1_dot.py) |
| Biên dịch và chạy tự động | [build.ps1](A1_v2/scripts/build.ps1) · [run_a1.ps1](A1_v2/scripts/run_a1.ps1) |
| Đo trên cả hai thiết bị hoặc chỉ CPU | [a1_benchmark.py](A1_v2/src/a1_benchmark.py) · [cpu_benchmark.py](A1_v2/src/cpu_benchmark.py) |
| Kiểm chứng và phân tích | [evidence.py](A1_v2/src/evidence.py) · [a1_analyze.py](A1_v2/src/a1_analyze.py) |
| Kiểm thử | [tests](A1_v2/tests/) |

[Lịch sử phát triển trên GitHub](https://github.com/hoangphan101004-coder/TTSS/commits/feat/tich-vo-huong-cpu-gpu/) · [Đặc tả OpenMP](https://www.openmp.org/specifications/) · [Đặc tả OpenCL](https://registry.khronos.org/OpenCL/)

## Tài liệu và minh chứng

- [Thiết kế PCAM](A1_v2/PCAM.md) và [ví dụ đầu vào, đầu ra](A1_v2/docs/a1/sample.json).
- [Nhật ký kiểm thử](A1_v2/results/native_tests.log) và [nhật ký đo](A1_v2/results/official20.log).
- [Hiệu suất CPU](A1_v2/results/official20/cpu_scaling.png) và [kết quả GPU](A1_v2/results/official20/gpu.png).
- [Đóng góp](CONTRIBUTIONS.md) và [nguồn, giấy phép](THIRD_PARTY_NOTICES.md).

Khi phân tích lại dữ liệu đã công bố, hãy sao chép thư mục `official20` rồi chạy phân tích trên bản sao để giữ nguyên các tệp gốc.
