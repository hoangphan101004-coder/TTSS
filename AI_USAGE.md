# Khai báo sử dụng AI trong bài A1

**Nhóm 99 · Tích vô hướng của hai véc-tơ trên CPU và GPU**

- **Người sử dụng** — Phan Huy Hoàng
- **Công cụ** — ChatGPT Work Mode và Codex
- **Phạm vi** — Tham vấn lý thuyết, lựa chọn thư viện, hỗ trợ viết và kiểm tra mã, chạy thử nghiệm, xử lý số liệu và biên soạn tài liệu.

Các câu hỏi dưới đây tóm tắt nội dung trao đổi theo từng chủ đề. Số liệu thực nghiệm được lấy từ các lần chạy chương trình trên máy của Hoàng. AI hỗ trợ tổ chức các lần chạy, kiểm tra số liệu và trình bày kết quả.

## 1. Lịch sử sử dụng

### 1.1. Tham vấn lý thuyết về tính toán song song

**Ngày 18/12/2026 · Phan Huy Hoàng · ChatGPT Work Mode / Codex**

- **Mục đích.** Làm rõ cách áp dụng bốn bước PCAM vào bài toán tích vô hướng và cách đánh giá hiệu quả song song hóa.
- **Tóm tắt câu hỏi.** Những phép tính nào có thể thực hiện độc lập? Vì sao nhiều luồng cùng cập nhật một biến tổng có thể cho kết quả sai? Khi tính hệ số tăng tốc, nên lấy thời gian của bản tuần tự hay thời gian OpenMP một luồng làm mốc?
- **Kết quả và phần đã sử dụng.** AI giải thích cách chia hai véc-tơ thành các đoạn, tính tổng riêng rồi gộp kết quả. Nhóm sử dụng cách phân tích này trong tài liệu PCAM và phần giải thích về hiệu suất.
- **Điều chỉnh của nhóm.** Phân biệt hai phép so sánh. Khi xét khả năng mở rộng của OpenMP, nhóm lấy bản OpenMP một luồng làm mốc. Khi so sánh với chương trình tuần tự, nhóm dùng thời gian C++ tuần tự.
- **Kiểm chứng.** Với 16 triệu phần tử, lấy 8,5515 ms chia cho 4,5919 ms được khoảng 1,86 lần. Nếu lấy mốc C++ tuần tự là 8,3982 ms, kết quả là khoảng 1,83 lần. Hai phép tính dùng cùng thời gian OpenMP bốn luồng.
- **Minh chứng.** Các commit `45735ab`, `c874198`, `7fe00e9` và tệp `A1_v2/PCAM.md`.

### 1.2. Tham vấn về thư viện và môi trường thực hiện

**Ngày 18–20/12/2026 · Phan Huy Hoàng · ChatGPT Work Mode / Codex**

- **Mục đích.** Xác định công cụ cần thiết cho từng phần của bài và phân biệt các gói Python với trình biên dịch, thư viện chạy và trình điều khiển thiết bị.
- **Tóm tắt câu hỏi.** Cần chuẩn bị những thư viện nào trên Windows để thực hiện A1? Máy đã có trình biên dịch C++ hỗ trợ OpenMP chưa? Thành phần nào phụ trách sinh dữ liệu, tính toán trên GPU và vẽ biểu đồ?
- **Kết quả và phần đã sử dụng.** AI hỗ trợ kiểm tra môi trường, chuẩn bị bộ công cụ biên dịch và xác định vai trò của các thành phần sau.

| Thành phần | Vai trò trong bài A1 |
|---|---|
| GCC 16.2.0 và thư viện libgomp | Biên dịch chương trình C++ và thực hiện vùng song song OpenMP trên CPU |
| OpenCL C 1.2 và trình điều khiển NVIDIA | Biên dịch và thực hiện phần tính tích vô hướng trên GPU |
| Python 3.12.10 | Điều khiển thí nghiệm, ghi kết quả và tổng hợp số liệu |
| NumPy 2.3.5 | Tạo các mảng đầu vào và cung cấp một phương án đối chiếu |
| Matplotlib | Vẽ biểu đồ từ kết quả thực nghiệm |

- **Điều chỉnh của nhóm.** Hoàng giữ yêu cầu sử dụng C++/OpenMP cho phép đo CPU chính thức. Các lần thử với Python và NumPy trước khi có trình biên dịch được tách khỏi phiên đo chính thức.
- **Kiểm chứng.** Đối chiếu cấu hình thực tế trong `environment.json` với `requirements.txt`, thông tin biên dịch và thông tin nguồn, giấy phép trong `THIRD_PARTY_NOTICES.md`.
- **Minh chứng.** Các commit `45735ab`, `f35888a` và `7fe00e9`.

### 1.3. Hỗ trợ viết mã, kiểm tra mã và thiết kế kiểm thử

**Ngày 18–20/12/2026 · Phan Huy Hoàng · ChatGPT Work Mode / Codex**

- **Mục đích.** Kiểm tra tính đúng của chương trình và phát hiện các trường hợp có thể gây sai lệch khi phân chia dữ liệu hoặc gộp kết quả.
- **Tóm tắt yêu cầu.** Hỗ trợ xây dựng và phản biện mã A1 theo từng bước. Kiểm tra trường hợp số phần tử không chia hết cho số luồng, nguy cơ tranh chấp dữ liệu, đồng bộ trên GPU, sai số dấu phẩy động và việc giải phóng tài nguyên khi xảy ra lỗi.
- **Kết quả và phần đã sử dụng.** Codex hỗ trợ viết mã C++/OpenMP và OpenCL, phần điều khiển bằng Python, các tệp lệnh biên dịch và chạy, bộ kiểm thử và mã xử lý kết quả. AI cũng hỗ trợ tái hiện lỗi đầu vào và bổ sung kiểm thử hồi quy.
- **Điều chỉnh của nhóm.** Hoàng quyết định phạm vi A1, thống nhất một bộ dữ liệu cho các phương án và yêu cầu đánh giá từng phần trước khi tổng hợp. Nhật ký không phân tách từng dòng mã do thành viên tự sửa với từng dòng do AI đề xuất.
- **Kiểm chứng.** Chương trình tính giá trị tham chiếu bằng cách cộng các tích nguyên với biến tích lũy 64 bit rồi chia cho 256. Nhật ký giai đoạn đầu ghi nhận việc tái hiện 6 lỗi đầu vào. Nhật ký ngày 20/12 ghi nhận 14/14 phép kiểm thử đạt. Với ba bộ dữ liệu của phiên chính thức, cả 1.080 bản ghi đều có sai số tuyệt đối bằng 0. Kết quả này chỉ áp dụng cho dữ liệu đã thử.
- **Minh chứng.** Các commit `eb41dc6`, `45735ab`, `c874198` và tệp `A1_v2/results/native_tests.log`.

### 1.4. Tổ chức thực nghiệm và phân tích số liệu

**Ngày 19–20/12/2026 · Phan Huy Hoàng · ChatGPT Work Mode / Codex**

- **Mục đích.** Kiểm tra tính công bằng khi so sánh thời gian trên CPU và GPU, đồng thời bảo đảm có thể đối chiếu các bảng tổng hợp với dữ liệu gốc.
- **Tóm tắt yêu cầu.** Hỗ trợ chạy các cấu hình A1, kiểm tra cách tính trung vị, khoảng tứ phân vị, hệ số tăng tốc và hiệu suất. Giải thích vì sao thời gian tính toán trên GPU khác thời gian toàn bộ phép tính.
- **Kết quả và phần đã sử dụng.** AI hỗ trợ chạy chương trình, ghi kết quả, viết phần tổng hợp CSV, dựng biểu đồ và soạn hướng dẫn tái lập.
- **Điều chỉnh của nhóm.** Nhóm chọn cùng điểm xuất phát là hai mảng đã có trong RAM và kết thúc khi CPU nhận được kết quả. Thời gian thực hiện riêng trên GPU được dùng để phân tích từng giai đoạn.
- **Kiểm chứng.** Theo nhật ký ban đầu, nhóm đã thực hiện 504 lượt thử trước phiên chính thức. Phiên `official20` có 3 kích thước, mỗi kích thước có 24 cấu hình. Mỗi cấu hình chạy 2 lượt làm nóng và 15 lượt đo chính thức. Tệp `official20.log` ghi 360 lượt hợp lệ cho mỗi kích thước. Các lượt làm nóng không được tính vào 1.080 bản ghi.
- **Minh chứng.** Các commit `c874198`, `9ffaa7d`, `7fe00e9` và thư mục `A1_v2/results/official20/`.

### 1.5. Soạn báo cáo và rà soát hồ sơ

**Ngày 26–28/12/2026 · Phan Huy Hoàng · ChatGPT Work Mode / Codex**

- **Mục đích.** Trình bày kết quả A1 trong báo cáo cuối kỳ và rà soát hồ sơ theo yêu cầu của học phần.
- **Tóm tắt yêu cầu.** Biên soạn báo cáo theo mẫu, kiểm tra lại số liệu, đối chiếu các tệp trên GitHub với yêu cầu B.1 và B.2, ghi rõ đóng góp và lịch sử sử dụng AI.
- **Kết quả và phần đã sử dụng.** AI hỗ trợ viết nội dung báo cáo, dàn trang LaTeX, vẽ lại biểu đồ từ số liệu gốc và biên soạn hai tệp khai báo.
- **Điều chỉnh của nhóm.** Hoàng xác định phạm vi bài A1 gồm CPU và GPU, yêu cầu phân biệt công việc của từng thành viên và ghi rõ phần tham vấn lý thuyết, công cụ và kiểm tra mã.
- **Kiểm chứng.** Đã tính lại trung vị của 72 cấu hình từ `raw.csv` và đối chiếu với `summary.csv`. Khi so sánh 4 và 8 luồng, báo cáo trình bày cả độ phân tán và kết quả từng lượt để tránh kết luận quá mức từ chênh lệch 0,0107 ms.
- **Minh chứng.** Dữ liệu thuộc commit `7fe00e9`. Báo cáo và lần biên soạn hồ sơ này chưa có commit riêng tại thời điểm ghi nhật ký.

## 2. Tuyên bố trách nhiệm

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và nội dung đã nộp. Mỗi thành viên có trách nhiệm tự rà soát, hiểu và giải thích được mã nguồn. Kết quả kiểm thử tự động là một phần minh chứng cho quá trình kiểm tra chương trình.
