# Khai báo sử dụng AI trong bài A2

**Nhóm 99 · Tấn công từ điển SHA-256 trên CPU**

- **Người sử dụng** — Chu Nguyễn Thành Long
- **Công cụ** — ChatGPT (17–21/12/2026) và Claude Code với mô hình Claude Opus 5.6 (từ 24/12/2026)
- **Phạm vi** — Tìm hiểu đề tài, chuẩn bị dữ liệu và chương trình, kiểm thử, đo thời gian, làm slide và báo cáo.

Các mục dưới đây nêu phần việc của Long và phần có AI hỗ trợ. Bản C++/OpenMP trong `src/` do Hoàng đưa vào ngày 22/12/2026, công cụ hỗ trợ được ghi trong các commit của bản đó.

## 1. Lịch sử sử dụng

### 1.1. Tìm hiểu bài toán

**Ngày 17/12/2026 · Chu Nguyễn Thành Long · ChatGPT**

- **Mục đích.** Hiểu yêu cầu của bài tấn công từ điển và lên thứ tự công việc cho phần CPU.
- **Phần Long thực hiện.**
  - Đọc ba tệp `data.py`, `models.py`, `reference.py` của nhóm, rồi đối chiếu quy tắc đầu vào và cách tìm kiếm trong bản đặc tả với mã đã có.
  - Xem ví dụ đổi vị trí trong một đoạn về vị trí trong cả từ điển, là điểm mấu chốt khi chia việc cho nhiều tiến trình.
  - Chọn Python 3.13.4 thay cho 3.12 của kế hoạch chung, tự cài môi trường và ghi lại cấu hình thật của máy i7-1255U.
- **Tóm tắt câu hỏi.** Giải thích đề tài cho người mới, hướng dẫn từng bước và không thao tác thay.
- **Phần AI hỗ trợ.** Giải thích mã, soạn khung đặc tả và bản thiết kế PCAM của phiên bản Python.
- **Kiểm chứng.** Long chạy lệnh kiểm tra Python, NumPy, kiến trúc 64 bit và Git.
- **Minh chứng.** Các commit `895956c`, `c5bd4b0` và `3059e3a`.

### 1.2. Hỗ trợ xây dựng dữ liệu và chương trình

**Ngày 17–26/12/2026 · Chu Nguyễn Thành Long · ChatGPT, Claude Code**

- **Mục đích.** Có bộ dữ liệu biết trước đáp số và một chương trình CPU chạy đúng trên bộ dữ liệu đó.
- **Phần Long thực hiện.**
  - Xây dựng phiên bản Python qua năm bước. Ở mỗi bước, Long đưa mã vào dự án, chạy kiểm thử, ghi nhật ký rồi mới commit.
  - Tạo và xác minh các bộ 1.000, 100.000 và 1.000.000 ứng viên bằng công cụ sinh dữ liệu của nhóm, hạt giống 20261206.
  - Khi chuyển sang dữ liệu lớn, tăng cỡ lô từ 128 lên 65.536 và cỡ đoạn từ 64 lên 4.096.

| Bước | Nội dung | Số kiểm thử đạt (cộng dồn) |
|---|---|---:|
| 1 | Tìm kiếm tuần tự | 4 |
| 2 | Chia đoạn và chạy nhiều tiến trình | 8 |
| 3 | Dừng sớm theo lô | 12 |
| 4 | Giao diện dòng lệnh | 14 |
| 5 | Kiểm tra đầu vào và dữ liệu sinh | 17 |

- **Tóm tắt yêu cầu.** Viết mã kèm cách kiểm tra cho từng bước. Về sau, bổ sung phần so sánh các cách chia việc và đồng bộ của OpenMP.
- **Phần AI hỗ trợ.** ChatGPT cung cấp phần lớn mã mẫu của bản Python. Claude viết `experiments/openmp_variants.cpp`.
- **Kiểm chứng.** Bộ mẫu nhỏ gồm 7 ứng viên, có từ trùng, chuỗi rỗng, khoảng trắng và ký tự NUL.
- **Minh chứng.** Các commit từ `b5fd29e` đến `9b44f81` và `5439466`. Bản Python đã được thay bằng bản C++/OpenMP nhưng vẫn xem được trong lịch sử tại `e989c33`.

### 1.3. Hỗ trợ kiểm thử và đo số liệu

**Ngày 17–28/12/2026 · Chu Nguyễn Thành Long · ChatGPT, Claude Code**

- **Mục đích.** Xác nhận chương trình trả về đúng vị trí khớp nhỏ nhất và thu số đo có thể tra lại.
- **Phần Long thực hiện.**
  - Kiểm tra 16 trường hợp trên bộ 1.000 ứng viên, gồm bốn loại đích, hai cách chạy và hai chế độ. Tất cả khớp đáp án có sẵn.
  - Chạy một phiên thử ngắn trên máy cá nhân, sau đó chạy phiên chính thức với 12 cấu hình. Mỗi cấu hình có 3 lượt làm nóng và 7 lượt đo, tổng cộng 84 lượt chính thức, lượt nào cũng đúng đáp số.
  - Lập bảng trung vị, nhỏ nhất, lớn nhất, hệ số tăng tốc, hiệu suất và ba biểu đồ của bản Python.
  - Giữ nguyên kết quả không như mong đợi: với một triệu ứng viên, bản tuần tự mất 521,1 ms, còn bản 2 tiến trình mất 622,8 ms.
- **Tóm tắt yêu cầu.** Lập kế hoạch đo, viết script đo và vẽ biểu đồ, đối chiếu kho mã với yêu cầu của thầy.
- **Phần AI hỗ trợ.** ChatGPT hỗ trợ kế hoạch đo và các script. Claude chạy phép so sánh các phương án OpenMP trên máy của Long.
- **Kiểm chứng.** Claude so bản C++ với `hashlib` trên 1.300 chuỗi và đều khớp. Khi bỏ `reduction`, ba lần thử sai 73, 53 và 59 lần trên 60.000 lần chạy mỗi lần thử. Khi có `reduction`, không lần nào sai.
- **Minh chứng.** Các commit `6d50c1d`, `87bf396`, `cb280fa`, `05de24e` và thư mục `results/openmp_variants/`.

### 1.4. Hỗ trợ thiết kế slide và báo cáo

**Ngày 24–31/12/2026 · Chu Nguyễn Thành Long · Claude Code**

- **Mục đích.** Trình bày bài A2 dễ hiểu và để mỗi con số trên slide, trong báo cáo đều có nguồn.
- **Phần Long thực hiện.**
  - Quyết định bố cục và phạm vi của slide: viết kỹ phần SHA-256, PCAM và kết luận, dùng lời dễ hiểu, không đưa bài A1 vào.
  - Bỏ slide về đợt đo 25/12, đồng thời phát hiện phần GPU còn sót trong tài liệu luyện nói và yêu cầu sửa.
  - Yêu cầu kiểm tra báo cáo theo đề bài, từ đó quyết định bổ sung chương A2 còn thiếu và cho soát lại toàn bộ trước khi đưa lên GitHub.
  - Chọn tài liệu tham khảo được giữ lại, thêm liên kết kho mã ở trang sau bìa và sắp xếp lại thư mục tài liệu.
- **Tóm tắt yêu cầu.** Làm slide theo mẫu HUST, ghép hai bản slide, soạn câu hỏi luyện tập về PCAM và OpenMP, viết chương A2 và soát báo cáo.
- **Phần AI hỗ trợ.** Claude lập checklist theo đề bài, soạn nháp slide, tài liệu luyện nói và tệp này, viết chữ và biểu đồ của chương 2 trong báo cáo.
- **Kiểm chứng.** Đã đối chiếu 160 số liệu trong báo cáo với tệp gốc bằng script của Claude, tất cả đều khớp. Long xem các bản nháp và yêu cầu sửa qua nhiều lượt.
- **Minh chứng.** Các commit `83e69fe`, `b6483dd`, `94cb6ca`, `9b4539f`, `ebd629f` và thư mục `tai_lieu/`.

## 2. Tuyên bố trách nhiệm

Long là người đặt yêu cầu, chọn phần được dùng, chạy phiên đo của bản Python và quyết định nội dung trình bày của phần A2 mình phụ trách. Cả nhóm cùng chịu trách nhiệm trước thầy về tính đúng đắn, bản quyền, số liệu và nội dung đã nộp, kể cả những phần có AI hỗ trợ.
