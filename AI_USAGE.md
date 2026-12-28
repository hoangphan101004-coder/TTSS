# Khai báo sử dụng AI

Phạm vi: bài A2, phần CPU (nhánh `feat/long-cpu`).

## Lịch sử

### 1. Tìm hiểu nội dung

- **Thời gian:** 17–21/12/2026
- **Người sử dụng:** Long
- **Công cụ:** ChatGPT
- **Mục đích:** tìm hiểu đề tài, cài môi trường, thiết kế theo PCAM
- **Prompt chính:** giải thích cho người mới, hướng dẫn từng bước
- **Phần đã sử dụng:** khung tài liệu đặc tả và thiết kế của bản Python đầu tiên
- **Chỉnh sửa của nhóm:** điền cấu hình máy thật
- **Kiểm chứng:** qua các kiểm thử ở lần 2

### 2. Hỗ trợ cài đặt lập trình

- **Thời gian:** 17–26/12/2026
- **Người sử dụng:** Long, Hoàng
- **Công cụ:** ChatGPT (bản Python, đã gỡ), Claude Opus 4.8 (bản C++ OpenMP), Claude Opus 5.6 (chương trình so sánh phương án)
- **Mục đích:** viết bản tuần tự, bản song song và script đo
- **Prompt chính:** viết mã kèm hướng dẫn kiểm tra; bổ sung phần so sánh các phương án OpenMP
- **Phần đã sử dụng:** phần lớn mã trong `src/`, `experiments/`, script biên dịch và đo, tài liệu trong `tai_lieu/`
- **Chỉnh sửa của nhóm:** thay bản Python bằng bản C++ OpenMP
- **Kiểm chứng:** đáp số trùng bản tuần tự; 1.300 chuỗi khớp `hashlib`; tránh race condition bằng `reduction(min:first)`; không dùng khoá nên không có deadlock; tính trên số nguyên nên không có sai số; bộ nhớ do `std::vector` quản lý

### 3. Hỗ trợ kiểm tra kết quả

- **Thời gian:** 24–28/12/2026
- **Người sử dụng:** Long
- **Công cụ:** Claude Opus 5.6
- **Mục đích:** đối chiếu số liệu, rà soát theo đề bài, soạn slide và báo cáo
- **Prompt chính:** kiểm tra theo yêu cầu của thầy; bổ sung chương A2; soát nội dung và hình thức
- **Phần đã sử dụng:** nội dung và biểu đồ của chương 2, một số sửa đổi ở các chương khác, slide lưu ngoài kho mã
- **Chỉnh sửa của nhóm:** Long bỏ các slide về bài A1 và đợt đo 25/12
- **Kiểm chứng:** 160 phép đối chiếu số liệu trong báo cáo với tệp gốc đều khớp

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp..
