# Khai báo sử dụng AI

Tài liệu này ghi nhận vai trò của công cụ AI trong nhánh, theo yêu cầu minh bạch
của đề bài.

## Có dùng AI để

- Hỗ trợ viết mã nguồn C++ (`src/sha256.hpp`, `src/dict_attack.cpp`) và các script
  biên dịch/đo (`build.ps1`, `run_bench.ps1`, `Makefile`).
- Soạn thảo tài liệu trong `README.md` và `docs/`.

## Không dùng AI để

- **Tạo số liệu thực nghiệm.** Mọi con số trong `results/` và trong tài liệu được
  sinh bằng cách **biên dịch và chạy thật** chương trình trên máy mô tả ở
  [docs/environment.md](docs/environment.md). `results/raw_bench.txt` là đầu ra thô
  do `run_bench.ps1` ghi lại; `summary.csv` và `scaling_by_N.csv` chỉ chép lại các
  con số đó.
- **Tạo log, biểu đồ hay trích dẫn giả.**

## Kiểm chứng tính đúng

- SHA-256 tự cài được đối chiếu với `hashlib` chuẩn ở mọi độ dài 0–55 byte (kể cả
  các biên đệm 54/55/56/63/64 byte): khớp hoàn toàn.
- Mỗi lượt benchmark tự đối chiếu chỉ số khớp của bản song song với bản tuần tự;
  mọi cấu hình đều trùng khớp.

Có thể tái lập mọi số liệu bằng `build.ps1` rồi `run_bench.ps1` (hoặc `make`); con
số tuyệt đối sẽ dao động theo máy và theo lượt, nhưng dạng tăng tốc không đổi.

## Nhật ký bổ sung

### Ngày 24/12/2026 — Tách commit và soạn slide

- Người sử dụng: Long.
- Công cụ: Claude Code (Claude Opus 5.6).
- Mục đích: đặt lại tên và tách commit của nhánh CPU, soạn slide thuyết trình.
- Tóm tắt prompt: đổi tên commit "thay toàn bộ…" cho đúng nội dung; đọc cả dự án
  để viết slide theo mẫu HUST Beamer; tách thành nhiều commit có tên riêng và
  ghi vào tệp này.
- Phần AI thực hiện:
  - Tách commit gốc `f166663` (Hoàng, 22/12/2026) thành bảy commit theo từng phần
    việc: `ddb861b`, `a3a6f4b`, `e12cd07`, `587092f`, `eb0fd30`, `ac90adc`, `c82d576`.
    Tác giả và ngày viết giữ theo commit gốc; ngày commit là ngày tách thật.
  - Viết mục khai báo này.
  - Soạn bản nháp slide LaTeX gồm bìa và 20 trang, kể cả hình và biểu đồ. Slide
    lưu ngoài kho mã.
- Nguồn số liệu trong slide: các tệp kết quả và tài liệu có sẵn trên ba nhánh. AI
  chỉ tính các đại lượng suy ra như triệu hash/giây và tỉ số thời gian, không tạo
  số đo mới.
- Kiểm chứng do AI chạy:
  - Nội dung tệp sau bảy commit trùng khớp hoàn toàn với commit gốc.
  - Biên dịch `src/dict_attack.cpp` và tìm đích ở đầu, giữa, cuối và không có trong
    từ điển 100.000 từ với 1, 4, 8 luồng: 12/12 lần đúng.
  - So `src/sha256.hpp` với `hashlib` trên 1.300 chuỗi dài 0–64 byte: khớp hết.
- Giới hạn: chưa ghi nhận phần rà soát của thành viên nhóm đối với slide. Slide chưa
  có thời gian GPU của bài A2 vì số liệu này chưa có trên kho mã.

Nhật ký dùng ChatGPT cho bản CPU Python trước đây (17–21/12/2026) được giữ trong
lịch sử tại commit `e989c33`, tệp `AI_USAGE.md`.
