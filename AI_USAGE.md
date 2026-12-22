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
