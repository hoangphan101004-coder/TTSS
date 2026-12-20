## Chuẩn bị môi trường CPU - Long

- Thời gian: 17/12/2026.
- Người sử dụng: Long.
- Công cụ: ChatGPT.
- Mục đích: tìm hiểu đề tài, lập kế hoạch và hướng dẫn cài môi trường CPU.
- Tóm tắt prompt: giải thích cho người mới; hướng dẫn từng bước,
  không thao tác thay; dùng Python 3.13 đang có trên máy.
- Kết quả tiếp nhận: tài liệu nhập môn, hướng dẫn môi trường,
  hướng dẫn Git và khung nội dung environment.md.
- Điều chỉnh: dùng Python 3.13.4 thay 3.12; điền cấu hình máy thực tế.
- Kiểm chứng: tự chạy các lệnh kiểm tra Python, thư viện CPU,
  NumPy, kiến trúc 64 bit và trạng thái Git.
- Giới hạn: chưa triển khai hoặc đo hiệu năng thuật toán CPU.
- Commit liên quan: 895956c .

## Soạn đặc tả CPU - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: giải thích mã dữ liệu hiện có và hỗ trợ viết đặc tả CPU.
- Prompt chính: giải thích data.py, models.py, reference.py;
  viết bản đặc tả đầy đủ .
- Phần tiếp nhận: bản đặc tả trong docs_cpu/specification.md.
- Kiểm chứng: đối chiếu quy tắc đầu vào và tìm kiếm tham chiếu
  với ba file mã nguồn đã đọc.
- Giới hạn: chưa triển khai hoặc kiểm thử chương trình CPU;
  thiết kế đầu ra và cách đo cần được thống nhất với nhóm.
Commit liên quan: c5bd4b0.

## Thiết kế chương trình CPU - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ thiết kế module, PCAM và giao diện hàm CPU.
- Prompt chính: hướng dẫn bước tiếp theo theo tài liệu;
  giải thích chỉ số cục bộ và toàn cục.
- Phần tiếp nhận: nội dung thiết kế trong docs_cpu/design.md.
- Kiểm chứng: đối chiếu với specification.md và xem ví dụ
  chuyển chỉ số cục bộ thành toàn cục.
- Giới hạn: chưa triển khai hoặc chạy kiểm thử các hàm;
  thiết kế cần được trao đổi với thành viên phụ trách GPU.
Commit liên quan: 3059e3a

## CPU tuần tự full và kiểm thử - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ hiện thực hàm CPU tuần tự và viết kiểm thử.
- Prompt chính: viết mã để sao chép và hướng dẫn kiểm tra.
- Phần tiếp nhận: search_serial_full trong cpu_long/serial.py
  và bộ kiểm thử tests_cpu/test_serial.py.
- Kiểm chứng: chạy ví dụ nhận (1, 7); chạy unittest đạt 4 phương thức,
  trong đó phương thức dữ liệu mẫu gồm 5 trường hợp con.
- Giới hạn: hàm lõi nhận đầu vào đã hợp lệ; chưa triển khai
  early, nhiều tiến trình hoặc đo hiệu năng.

## CPU song song full và kiểm thử - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ chia đoạn dữ liệu, chạy nhiều tiến trình
  và kiểm thử kết quả.
- Prompt chính: hướng dẫn tiếp tục triển khai phần CPU song song.
- Phần tiếp nhận: parallel.py, check_parallel.py và test_parallel.py.
- Kiểm chứng: chạy kiểm tra ban đầu với 1, 2, 4 worker;
  chạy bộ unittest gồm 8 phương thức và tất cả đều đạt.
- Nội dung đã kiểm tra: chia đoạn, chỉ số khớp nhỏ nhất,
  số ứng viên đã băm, dữ liệu nhỏ/rỗng và tham số sai.
- Giới hạn: chưa triển khai early theo lô; chưa đo hiệu năng;
  chưa kiểm thử toàn bộ các trường hợp lỗi và dữ liệu lớn.

## CPU early theo lô và kiểm thử - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ triển khai dừng theo lô cho CPU tuần tự
  và CPU nhiều tiến trình.
- Prompt chính: hướng dẫn tiếp tục sau khi hoàn thành chế độ full.
- Phần tiếp nhận: hai hàm early, script kiểm tra ban đầu
  và bộ kiểm thử test_early.py.
- Kiểm chứng: chạy ví dụ với batch_size 2 và 3;
  chạy toàn bộ 12 phương thức kiểm thử CPU và đều đạt.
- Nội dung đã kiểm tra: ranh giới lô, lô cuối ngắn, từ trùng,
  dữ liệu nhỏ/rỗng, số ứng viên đã xét và batch_size không hợp lệ.
- Giới hạn: chưa đo hiệu năng; hàm lõi vẫn yêu cầu đầu vào
  được kiểm tra hợp lệ trước khi gọi.

## CLI CPU và kiểm thử tích hợp - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ nhận tham số, kiểm tra đầu vào,
  gọi thuật toán CPU và xuất kết quả JSON.
- Prompt chính: hướng dẫn triển khai lớp chạy chương trình
  sau khi hoàn thành full và early.
- Phần tiếp nhận: cpu_long/cli.py, tests_cpu/test_cli.py
  và mô tả phạm vi đo thời gian.
- Kiểm chứng: chạy CLI tuần tự/song song, full/early;
  kiểm tra target sai; chạy toàn bộ 14 test và đều đạt.
- Kiểm thử tích hợp xác nhận dữ liệu sai sau vị trí khớp
  vẫn bị từ chối trước khi tìm kiếm.
- Giới hạn: chưa thực nghiệm hiệu năng với dữ liệu lớn;
  chưa có phép đo dùng pool có sẵn.

## Kiểm tra hợp đồng đầu vào và dữ liệu sinh - Long

- Thời gian: 17/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ kiểm thử đầu vào và đối chiếu CPU với manifest.
- Prompt chính: hướng dẫn bước chuẩn bị dữ liệu thực nghiệm.
- Phần tiếp nhận: test_input_contract.py, check_generated.py
  và hướng dẫn trong docs_cpu/datasets.md.
- Kiểm chứng: 17 test đạt; xác minh bộ pilot thành công;
  16 trường hợp CPU trên n1000 khớp manifest.
- Giới hạn: chưa kiểm tra bộ lớn và chưa đo hiệu năng.

## Chuẩn bị script benchmark CPU - Long

- Thời gian: 18/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ lập kế hoạch và viết script đo CPU.
- Phần tiếp nhận: benchmark_plan.md, benchmark.py
  và hướng dẫn lưu dữ liệu thô cùng metadata.
- Kiểm chứng hiện tại: chạy --help thành công;
  dữ liệu thực nghiệm đã được xác minh và đối chiếu CPU.
- Giới hạn: chưa chạy thử vòng đo hoặc benchmark chính thức.

## Cập nhật việc sử dụng AI - Long

- Ngày cập nhật: 19/12/2026.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ giải thích, cung cấp mã mẫu,
  hướng dẫn thao tác và ghi chép quá trình thực hiện.
- Prompt chính: yêu cầu hướng dẫn từng bước và cung cấp
  mã đầy đủ để sao chép vào dự án.
- Phần tiếp nhận bổ sung: mã tổng hợp trong
  cpu_long/summarize.py và giải thích các trường kết quả.
- Phân định đóng góp:
  - AI cung cấp phần lớn mã mẫu và khung tài liệu
    trong quá trình hướng dẫn.
  - Tôi thực hiện thao tác trên máy, lưu file,
    chạy các lệnh và gửi kết quả để được hỗ trợ.
  - Những chỉnh sửa tôi tự thực hiện cần được ghi cụ thể,
    không mặc định toàn bộ mã là do tôi tự viết.
- Trạng thái cập nhật: đã chạy chương trình thực nghiệm
  và đã tạo summary.csv.
- Giới hạn: việc chương trình chạy thành công không tự
  chứng minh rằng tôi đã hiểu hoặc rà soát mọi dòng mã.

## Bổ sung khai báo sử dụng AI - 19/12/2026

- Người sử dụng: Long.
- Công cụ: ChatGPT.
- Mục đích: hỗ trợ tạo script vẽ biểu đồ và chuẩn bị hồ sơ đồ án.
- Phần tiếp nhận: mã mẫu tạo biểu đồ, gợi ý bố cục slide
  và nội dung ghi nhận đóng góp cá nhân.
- Kiểm chứng: đã tạo được ba hình biểu đồ; chưa xác nhận
  độc lập tính chính xác của toàn bộ nội dung biểu đồ.
- Commit liên quan đến khai báo trước đó: 11dea25.
- Commit ghi nhận đóng góp: 01a9d9f.

### Ngày 21/12/2026 — Rà soát hồ sơ CPU

- Người sử dụng: Long.
- Công cụ: ChatGPT.
- Mục đích: Đối chiếu hồ sơ trên GitHub với yêu cầu nộp bài.
- Tóm tắt prompt: Kiểm tra phần CPU còn thiếu và hướng dẫn bổ sung từng mục.
- Kết quả AI cung cấp: Checklist, gợi ý nội dung README và lệnh Git.
- Phần đã sử dụng và chỉnh sửa: [Ghi phần đã giữ, sửa hoặc tự bổ sung.]
- Cách kiểm chứng: [Ghi những tệp, số liệu hoặc thao tác bạn đã tự đối chiếu.]
- Commit liên quan: 87bf396 (bảng tổng hợp và ba biểu đồ CPU).