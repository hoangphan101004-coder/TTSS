# Khai báo sử dụng AI

Phạm vi: nhánh `cpu`, tên cũ `feat/long-cpu` đến 28/12/2026 (bài A2, phần CPU).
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

### 7. Ghép hai bản slide và đo bổ sung các phương án OpenMP

- [x] **Thời gian:** 25–26/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** ghép hai bản slide thành một bản hoàn chỉnh, bổ sung phần còn thiếu so với đề bài
- [x] **Tóm tắt prompt:** so sánh và tối ưu bản slide đang dùng với một bản slide khác, bổ sung nếu còn thiếu
- [x] **Kết quả:** slide 26 trang; chương trình `experiments/openmp_variants.cpp` so các cách lập lịch và đồng bộ, đo riêng phần đọc tệp; PDF luyện nói sửa theo slide mới
- [x] **Phần đã sử dụng:** slide và PDF (lưu ngoài kho mã); chương trình đo do AI viết, kết quả ở `results/openmp_variants/`; không dùng số của đợt đo 25/12 trong bản slide kia vì chưa có tệp gốc
- [ ] **Chỉnh sửa của nhóm:** Long bỏ slide về đợt đo 25/12; _Long điền thêm sau khi tự chạy lại chương trình đo và duyệt slide_
- [x] **Kiểm chứng (AI chạy trên i7-1255U):** ba lần đo cho cùng nhận xét; mọi phương án trả đúng chỉ số của bản tuần tự; bỏ `reduction` sai 73, 53 và 59 lần trên 60.000 lần chạy, có `reduction` không sai; 211 phép đối chiếu trên slide và 49 phép trong PDF đều khớp nguồn
- [x] **Commit liên quan:** commit cập nhật tệp này

### 8. Kiểm tra báo cáo và bổ sung chương A2

- [x] **Thời gian:** 27/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** đối chiếu báo cáo LaTeX với đề bài, bổ sung phần A2 còn thiếu
- [x] **Tóm tắt prompt:** kiểm tra báo cáo đã đủ chưa, viết thành checklist theo yêu cầu của thầy; bổ sung chương A2
- [x] **Kết quả:** checklist 33 mục; chương 2 viết lại (PCAM, thuật toán, đồng bộ, môi trường, ba kích thước dữ liệu, so sánh phương án, thời gian đọc tệp); ba biểu đồ kèm script vẽ; sửa các câu về A2 ở chương 3, 4 và danh mục tài liệu
- [x] **Phần đã sử dụng:** chữ, bảng và biểu đồ của chương 2 do AI viết, có giữ lại một số đoạn của bản báo cáo trước; mã LaTeX ở `docs/bao_cao/`; số liệu lấy từ `results/`
- [ ] **Chỉnh sửa của nhóm:** _Long và Hoàng điền sau khi đọc và sửa báo cáo_
- [x] **Kiểm chứng (AI chạy):** 50 phép đối chiếu bảng và số liệu của chương 2, 3, 4 với tệp gốc đều khớp; báo cáo biên dịch được bằng XeLaTeX, không tràn khung (máy thử thiếu ba gói nên thay tạm phần đầu trang, khung bìa và phông ký hiệu)
- [x] **Commit liên quan:** commit cập nhật tệp này

### 9. Soát báo cáo và đưa lên GitHub

- [x] **Thời gian:** 28/12/2026
- [x] **Người sử dụng:** Long
- [x] **Công cụ/mô hình:** Claude Code (Claude Opus 5.6)
- [x] **Mục đích:** soát nội dung và hình thức báo cáo trước khi nộp, đưa báo cáo lên kho mã
- [x] **Tóm tắt prompt:** soát lại nội dung và hình thức, sau đó đưa lên GitHub
- [x] **Kết quả:** chương 1 thêm cờ biên dịch, bảng tăng tốc, hiệu suất và IQR ở hai kích thước nhỏ; chương 2 nêu rõ chênh lệch với phiên đo 25/12 trên slide và việc dùng AI; sửa dòng lẻ, trang gần trống và khoảng cách bảng
- [x] **Phần đã sử dụng:** các sửa đổi trên, ở `docs/bao_cao/` và `docs/Bao cao TTSS.pdf`; số liệu thêm vào chương 1 tính từ `summary.csv` của phiên `official20`
- [ ] **Chỉnh sửa của nhóm:** _Long và Hoàng điền sau khi đọc và sửa báo cáo_
- [x] **Kiểm chứng (AI chạy):** 110 phép đối chiếu của chương 1 và 50 phép của chương 2, 3, 4 với tệp gốc đều khớp; 1.300 chuỗi dài 0–64 byte khớp `hashlib`; xem từng trang của bản PDF 40 trang, không tràn khung (máy biên dịch thiếu ba gói nên thay tạm như mục 8)
- [x] **Commit liên quan:** commit đưa báo cáo vào `docs/` và commit cập nhật tệp này

## Đối chiếu quy định của đề bài

- [x] **Số liệu, log, trích dẫn:** không do AI bịa ra; `results/` là đầu ra chạy chương trình ngày 22/12/2026 (theo khai báo cũ của nhánh), riêng `results/openmp_variants/` do Claude chạy trên laptop của Long đêm 25/12 và rạng sáng 26/12/2026
- [x] **Race condition:** dữ liệu dùng chung chỉ đọc, `first` gộp bằng `reduction(min:first)`; `experiments/` cố ý có một bản bỏ `reduction` để minh hoạ lỗi
- [x] **Deadlock:** chương trình chính không dùng khoá hay `critical`; `experiments/` dùng `critical` để so sánh, không lồng nhau
- [x] **Sai số:** băm và so khớp bằng số nguyên, không có sai số dấu phẩy động
- [x] **Rò rỉ tài nguyên:** bộ nhớ do `std::vector` quản lý, không cấp phát thủ công
- [x] **Nguồn thuật toán:** SHA-256 theo chuẩn NIST FIPS 180-4
- [ ] **Dữ liệu gửi lên AI:** không có dữ liệu cá nhân, khoá truy cập, mã riêng tư hoặc đề chưa công bố

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.

- [ ] Long đã đọc tệp này, hiểu và bảo vệ được mọi dòng mã trong nhánh
- [ ] Hoàng đã đọc tệp này, hiểu và bảo vệ được mọi dòng mã trong nhánh
