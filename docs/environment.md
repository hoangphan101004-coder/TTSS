# Môi trường thực nghiệm

Mọi số liệu trong `results/` được đo trên máy dưới đây.

| Hạng mục | Giá trị |
|---|---|
| CPU | Intel Core i7-13650HX, 14 lõi (6 hiệu năng P + 8 tiết kiệm E), 20 luồng |
| RAM | 16 GB |
| Hệ điều hành | Windows 11, build 26300 |
| Trình biên dịch | GCC 16.2.0 (WinLibs MinGW-w64, POSIX threads, UCRT), cài qua `winget` |
| OpenMP | `libgomp` đi kèm GCC |
| Cờ biên dịch | `-O3 -std=c++17 -fopenmp` (bản Windows thêm `-static` để không phụ thuộc DLL runtime) |
| Dữ liệu | Từ điển JSONL ASCII 0–55 byte, seed `20261206` |
| Phiên đo | `openmp-20261222`; 3 lượt làm nóng + 7 lượt đo, lấy trung vị |

## Ghi chú về số đo

- Con số tuyệt đối thay đổi theo lượt chạy (tần số turbo, nhiệt độ, tác vụ nền).
  Dùng trung vị của 7 lượt (sau 3 lượt làm nóng) để giảm nhiễu.
- Đo trong cửa sổ terminal thật (ngoài IDE). Chạy bên trong một số môi trường ảo
  hoá nhẹ có thể cho thời gian tuyệt đối cao hơn nhưng dạng tăng tốc không đổi.
- Việc đọc dữ liệu từ đĩa nằm **ngoài** vùng đo; chỉ tính thời gian tìm kiếm.
