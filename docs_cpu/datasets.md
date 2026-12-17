# Dữ liệu thực nghiệm CPU

## Bộ chạy thử

- Công cụ sinh: src.generate_data của nhóm.
- Seed: 20261206.
- Thư mục: data_cpu/pilot_v1.
- Gồm bộ small 9 ứng viên và bộ n1000 có 1.000 ứng viên.
- Dữ liệu được sinh cục bộ, không đưa các file lớn vào Git.

## Tái tạo

Chạy từ thư mục gốc TTSS.
Đường dẫn đầu ra phải chưa tồn tại.

```powershell
.\.venv\Scripts\python.exe -m src.generate_data --output data_cpu/pilot_v1 --sizes 1000 --seed 20261206
```

## Xác minh

Nếu dữ liệu đã tồn tại, chạy xác minh thay vì sinh đè:

```powershell
.\.venv\Scripts\python.exe -m src.verify_data data_cpu/pilot_v1/manifest.json
```

## Đối chiếu CPU

```powershell
.\.venv\Scripts\python.exe -m tests_cpu.check_generated data_cpu/pilot_v1/manifest.json --dataset n1000
```

Đã chạy đạt 16 trường hợp: 4 target, 2 engine và 2 chế độ.
Đây là kiểm tra tính đúng, chưa phải benchmark.
Manifest lưu checksum, target và đáp án của dữ liệu.