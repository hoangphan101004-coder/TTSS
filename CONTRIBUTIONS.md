# Nội dung nhánh

Nhánh này chứa lời giải bài **A2 – tấn công từ điển SHA-256**, cài đặt song song
trên CPU bằng **C++ OpenMP** (nhiều luồng chia sẻ bộ nhớ), kèm bản tuần tự làm mốc.

## Thành phần

- Cài đặt SHA-256 thuần C++ và chương trình tìm kiếm tuần tự/song song: `src/`.
- Công cụ biên dịch và đo: `Makefile`, `build.ps1`, `run_bench.ps1`.
- Kết quả đo thật: `results/`.
- Tài liệu (đặc tả, thiết kế PCAM + reduction, môi trường, phương pháp đo): `docs/`.

## Khai báo AI

Vai trò của công cụ AI được ghi ở [AI_USAGE.md](AI_USAGE.md). Số liệu thực nghiệm
là kết quả chạy thật, không do AI tạo.

> Phân công cụ thể giữa các thành viên do nhóm bổ sung.
