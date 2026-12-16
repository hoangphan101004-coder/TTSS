# Môi trường phát triển CPU của Long

## Cấu hình máy

- Hệ điều hành: Windows 11 Home Single Language.
- Phiên bản Windows: 26H2, OS Build 26300.10253.
- CPU: 12th Gen Intel Core i7-1255U.
- Số lõi vật lý: 10.
- Số luồng logic: 12.
- RAM: 16 GB DDR4, 2667 MT/s.

## Công cụ đã sử dụng

- Python: 3.13.4, 64 bit.
- Git: 2.56.1.windows.2.
- Trình soạn thảo: VS Code, có extension Python.
- Môi trường ảo: .venv.
- NumPy: 2.3.5.

## Điều chỉnh so với kế hoạch

- Dùng Python 3.13.4 thay Python 3.12.

## Tạo môi trường

Chạy trong PowerShell tại thư mục gốc TTSS.
Máy cần cài sẵn Python 3.13.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.3.5
```

Trong VS Code, nhấn Ctrl + Shift + P, chọn
Python: Select Interpreter rồi chọn .venv\Scripts\python.exe.

## Kết quả kiểm tra môi trường

- Python chạy từ .venv\Scripts\python.exe.
- Import hashlib, concurrent.futures, multiprocessing và unittest thành công.
- Import NumPy thành công, phiên bản 2.3.5.
- Python được xác nhận là bản 64 bit.
- Git bỏ qua thư mục .venv.