# Khai báo sử dụng AI

Phạm vi: nhánh `feat/long-cpu` (bài A2, phần CPU).
Ô `[x]` là mục đã có căn cứ trong kho mã hoặc nhật ký. Ô `[ ]` là mục thành viên phải tự điền hoặc xác nhận.

## Lịch sử

### 1. Bản CPU bằng Python (đã gỡ khỏi nhánh, xem lại tại commit `e989c33`)

- [x] **Thời gian:** 17–21/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** ChatGPT (nhật ký cũ không ghi phiên bản)
- [x] **Mục đích:** tìm hiểu đề tài, cài môi trường, viết đặc tả, thiết kế PCAM, viết mã, kiểm thử và script đo
- [x] **Tóm tắt prompt:** giải thích cho người mới, hướng dẫn từng bước; viết mã để sao chép và hướng dẫn kiểm tra
- [x] **Kết quả:** mã mẫu bản tuần tự, nhiều tiến trình và dừng sớm; bộ kiểm thử; script đo và vẽ biểu đồ; khung tài liệu
- [x] **Phần đã sử dụng:** AI cung cấp phần lớn mã mẫu và khung tài liệu; Long tích hợp, chạy lệnh và thu kết quả
- [x] **Chỉnh sửa của nhóm:** dùng Python 3.13.4 thay cho 3.12, điền cấu hình máy thật
- [x] **Kiểm chứng:** 17 kiểm thử đạt, 16 trường hợp trên bộ 1.000 từ khớp đáp án; chưa kiểm tra độc lập ba biểu đồ
- [x] **Commit liên quan:** `895956c` đến `e989c33` (nhật ký chi tiết từng ngày: `AI_USAGE.md` tại `e989c33`)

### 2. Bản CPU bằng C++ OpenMP (bản đang dùng)

- [x] **Thời gian:** 22/12/2026
- [x] **Người sử dụng:** Hoàng (theo tác giả commit)
- [x] **Công cụ/mô hình:** Claude Opus 4.8 (theo dòng `Co-Authored-By` của commit)
- [x] **Mục đích:** thay bản Python bằng bản C++ OpenMP
- [ ] **Tóm tắt prompt:** _Hoàng điền_
- [x] **Kết quả:** `src/`, `Makefile`, `build.ps1`, `run_bench.ps1`, `README.md`, `docs/`
- [x] **Phần đã sử dụng:** mã nguồn, script và tài liệu trên, hiện có trong nhánh
- [ ] **Chỉnh sửa của nhóm:** _Hoàng điền_
- [x] **Kiểm chứng:** chạy trên i7-13650HX, đầu ra ở `results/raw_bench.txt`; đích ở đầu, giữa, cuối và không có trong từ điển đều cho kết quả đúng với 1 và 8 luồng; SHA-256 khớp `hashlib` (theo khai báo cũ, không kèm script)
- [x] **Commit liên quan:** commit gốc `f166663` (không còn trong lịch sử nhánh), đã tách thành `ddb861b`, `a3a6f4b`, `e12cd07`, `587092f`, `eb0fd30`, `ac90adc`, `c82d576` (xem mục 3)

### 3. Tách commit và soạn slide

- [x] **Thời gian:** 24/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** tách và đặt lại tên commit của bản OpenMP, soạn nháp slide
- [x] **Tóm tắt prompt:** đổi tên commit "thay toàn bộ…" cho đúng nội dung; tách thành nhiều commit có tên riêng; đọc cả dự án để viết slide theo mẫu HUST Beamer
- [x] **Kết quả:** một commit của Hoàng tách thành bảy, giữ tác giả và ngày viết gốc, ngày commit là ngày tách thật; nháp slide LaTeX, kể cả hình và biểu đồ vẽ từ số liệu có sẵn
- [x] **Phần đã sử dụng:** bảy commit ở mục 2; nháp slide (lưu ngoài kho mã)
- [ ] **Chỉnh sửa của nhóm:** _Long điền phần đã sửa trong slide_
- [x] **Kiểm chứng (AI chạy):** nội dung sau khi tách trùng commit gốc; 12/12 lần tìm đúng với 1, 4, 8 luồng; 1.300 chuỗi khớp `hashlib`
- [x] **Commit liên quan:** bảy commit ở mục 2 và `83e69fe`

### 4. Rà soát hồ sơ và viết lại tệp này

- [x] **Thời gian:** 25/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** đối chiếu kho mã với đề bài, rút gọn khai báo AI, góp ý slide
- [x] **Tóm tắt prompt:** kiểm tra kho mã theo yêu cầu của thầy; viết lại phần AI usage ngắn gọn dạng checklist; xem slide cần sửa gì
- [x] **Kết quả:** danh sách mục còn thiếu, tệp khai báo này, danh sách góp ý slide
- [x] **Phần đã sử dụng:** tệp khai báo này
- [ ] **Chỉnh sửa của nhóm:** _Long điền sau khi duyệt_
- [x] **Kiểm chứng (AI chạy trên i7-1255U):** 1.306 chuỗi khớp `hashlib`; 48/48 lần trả đúng chỉ số nhỏ nhất khi đích bị trùng; số đo của lần này không đưa vào `results/`
- [x] **Commit liên quan:** commit cập nhật tệp này

### 5. Sửa slide

- [x] **Thời gian:** 25/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** sửa slide theo danh sách góp ý ở mục 4
- [x] **Tóm tắt prompt:** sửa slide theo danh sách góp ý; không chỉnh sửa nhánh GPU của Hoàng; chọn bản không có bài A1
- [x] **Kết quả:** sửa các câu sai so với mã, gộp slide trùng ý, viết lại slide SHA-256, thêm một slide kết quả theo kích thước từ điển; ba slide bài A1 có soạn nhưng không dùng
- [x] **Phần đã sử dụng:** chữ, bảng và biểu đồ do AI viết trong bản slide không có A1 (lưu ngoài kho mã); số liệu lấy từ `results/` của nhánh này và `docs/evidence/` của nhánh `feat/hoang-gpu`
- [ ] **Chỉnh sửa của nhóm:** Long bỏ ba slide bài A1; _Long điền thêm sau khi duyệt slide_
- [x] **Kiểm chứng (AI chạy):** 94 phép đối chiếu số liệu và điểm biểu đồ trên slide với tệp kết quả gốc đều khớp; slide biên dịch không lỗi, không tràn khung
- [x] **Commit liên quan:** commit cập nhật tệp này

### 6. Sửa slide đợt hai và soạn tài liệu luyện thuyết trình

- [x] **Thời gian:** 25/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** rà lại slide, chuẩn bị lời nói và câu hỏi của thầy
- [x] **Tóm tắt prompt:** tự rà soát và chỉnh sửa slide; viết một bản PDF để học cách thuyết trình; soạn 10–20 câu thầy có thể hỏi, chủ yếu về PCAM và OpenMP
- [x] **Kết quả:** thêm một slide ví dụ PCAM, sửa chữ ở sáu slide; PDF 11 trang gồm lời nói từng slide và 20 câu hỏi kèm trả lời; một chương trình thử nhỏ so `static`, `dynamic`, `critical` và trường hợp bỏ `reduction`
- [x] **Phần đã sử dụng:** slide 20 trang; PDF và chương trình thử chỉ để luyện tập (đều lưu ngoài kho mã)
- [ ] **Chỉnh sửa của nhóm:** _Long điền sau khi luyện_
- [x] **Kiểm chứng (AI chạy):** 110 phép đối chiếu trên slide và 43 phép đối chiếu trong PDF đều khớp tệp gốc; chương trình thử chạy trên i7-1255U, số đo không đưa vào `results/` hay slide
- [x] **Commit liên quan:** commit cập nhật tệp này

## Đối chiếu quy định của đề bài

- [x] **Số liệu, log, trích dẫn:** không do AI bịa ra; `results/` là đầu ra chạy chương trình ngày 22/12/2026 (theo khai báo cũ của nhánh)
- [x] **Race condition:** dữ liệu dùng chung chỉ đọc, `first` gộp bằng `reduction(min:first)`
- [x] **Deadlock:** không dùng khoá hay `critical`
- [x] **Sai số:** băm và so khớp bằng số nguyên, không có sai số dấu phẩy động
- [x] **Rò rỉ tài nguyên:** bộ nhớ do `std::vector` quản lý, không cấp phát thủ công
- [x] **Nguồn thuật toán:** SHA-256 theo chuẩn NIST FIPS 180-4
- [ ] **Dữ liệu gửi lên AI:** không có dữ liệu cá nhân, khoá truy cập, mã riêng tư hoặc đề chưa công bố

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.

- [ ] Long đã đọc tệp này, hiểu và bảo vệ được mọi dòng mã trong nhánh
- [ ] Hoàng đã đọc tệp này, hiểu và bảo vệ được mọi dòng mã trong nhánh
