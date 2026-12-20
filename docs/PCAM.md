# Thiết kế PCAM của phần GPU

**Phạm vi** — Phan Huy Hoàng, bài A2, nhánh `feat/hoang-gpu`. Tài liệu giải thích bốn quyết định thiết kế ở mức khái niệm và cách đánh giá kết quả bằng dữ liệu tổng hợp. Hồ sơ của Long trên nhánh CPU được quản lý riêng.

## 1. Partitioning — Phân chia

Đơn vị phân tích là một bộ dữ liệu tổng hợp và một cấu hình thí nghiệm. Phân biệt công việc độc lập trên từng phần dữ liệu với phần tổng hợp kết quả chung. Kết quả của bản tuần tự là mốc kiểm chứng tính đúng.

**Tiêu chí kiểm tra** — Các phần phải bao phủ đúng phạm vi đã khai báo. Cần phân biệt kết quả trên toàn bộ dữ liệu với kết quả của một lượt dừng trước khi xử lý hết.

## 2. Communication — Trao đổi

Máy chủ quản lý dữ liệu và tiếp nhận kết quả từ GPU. Việc chuyển dữ liệu qua ranh giới CPU–GPU tiêu tốn thời gian dù không thuộc phần tính toán của kernel. Khi trình bày, tách thời gian truyền theo hai chiều, thời gian kernel và thời gian toàn trình.

**Tiêu chí kiểm tra** — Kết quả cuối phải có cùng ý nghĩa với bản tham chiếu. Chỉ đối chiếu những khoảng thời gian có cùng điểm bắt đầu và kết thúc.

## 3. Agglomeration — Gom việc

Các phần việc nhỏ được gom thành lô. Một lô thuộc một lượt chạy, còn một cấu hình có nhiều lượt lặp. Ba đơn vị này phục vụ các mục đích khác nhau. Lô mô tả tổ chức công việc, lượt chạy là đơn vị đo, cấu hình là đơn vị tổng hợp thống kê.

**Tiêu chí kiểm tra** — Không coi mỗi lô là một lần đo độc lập. Trong phiên ngày 13/12, mỗi cấu hình có ba lượt làm nóng và bảy lượt chính thức. Chỉ bảy lượt chính thức được đưa vào thống kê thời gian.

## 4. Mapping — Ánh xạ

CPU đảm nhiệm điều phối, kiểm tra kết quả và ghi nhận số liệu. GPU đảm nhiệm phần tính toán song song. Ánh xạ logic trong OpenCL và tài nguyên vật lý của thiết bị là hai khái niệm riêng. Không thể dùng số work-item làm số lõi vật lý để suy ra hiệu suất.

**Tiêu chí kiểm tra** — Ghi rõ thiết bị, môi trường và mốc so sánh. Hệ số tăng tốc trong một nhóm cấu hình GPU chưa cho biết mức tăng tốc so với CPU của Long. Chưa có đủ căn cứ trong hồ sơ này để kết luận về hiệu suất song song của cả nhóm.

## Giới hạn của minh chứng

[Bảng kiểm chứng](evidence/README.md) xác nhận số lượt, trạng thái kiểm tra và cách phân loại mẫu. Các thông tin này không chứng minh mọi cách phân chia đều đúng hoặc chương trình hoàn toàn không có lỗi đồng bộ.
