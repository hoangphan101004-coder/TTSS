# Phân công và đóng góp của các thành viên

**Nhóm 99 · Học phần Lập trình tính toán song song**

| Thành viên | Phần việc chính | Tỷ lệ đóng góp |
|---|---|---:|
| Phan Huy Hoàng | Phụ trách A1, chuyển A2 sang C++/OpenMP và thực hiện đợt đo trên máy của Hoàng | 50% |
| Chu Nguyễn Thành Long | Phụ trách phiên bản A2 ban đầu, kiểm thử, tổng hợp kết quả, rà soát hồ sơ và chuẩn bị phần trình bày A2 | 50% |
| **Tổng cộng** | | **100%** |

Tỷ lệ trên là mức tự đánh giá cho toàn bộ đồ án. Nhóm tính cả công việc nghiên cứu, thử nghiệm, kiểm chứng và chuẩn bị thuyết trình. Các mã commit dưới đây giúp đối chiếu phần việc của từng người với lịch sử Git.

## 1. Phan Huy Hoàng

**Bài A1 – Tích vô hướng của hai véc-tơ.** Hoàng phụ trách từ khâu thiết kế theo PCAM đến khâu tổng hợp kết quả. Hoàng lựa chọn C++/OpenMP cho CPU và OpenCL cho GPU, xác định phạm vi đo, tổ chức kiểm thử và so sánh thời gian của các phương án trên cùng bộ dữ liệu.

| Công việc | Commit |
|---|---|
| Xây dựng phần tính toán trên GPU và phép gộp tổng | `eb41dc6` |
| Bổ sung bản C++ tuần tự và OpenMP | `45735ab` |
| Kiểm tra kết quả và thu thập số liệu thực nghiệm | `c874198` |
| Tổng hợp số liệu, lập bảng và vẽ biểu đồ | `9ffaa7d` |
| Hoàn thiện hướng dẫn, tài liệu PCAM và minh chứng thực nghiệm | `f35888a`, `7fe00e9` |

Phiên đo A1 ngày 20/12/2026 có 72 cấu hình và 1.080 lượt đo chính thức. Các thay đổi được chia thành commit theo chức năng sau khi đo. Tệp `source_manifest.json` lưu dấu vết phiên bản mã tại thời điểm thực nghiệm.

**Bài A2 – Phần thực nghiệm trên CPU.** Hoàng phụ trách chuyển từ bản thử nghiệm sang C++/OpenMP, chuẩn bị môi trường biên dịch, ghi nhận kết quả và cập nhật tài liệu. Các commit ngày 22/12/2026 gồm `ddb861b`, `a3a6f4b`, `e12cd07`, `587092f`, `eb0fd30`, `ac90adc` và `c82d576`.

## 2. Chu Nguyễn Thành Long

**Bài A2 – Thiết kế và thử nghiệm ban đầu.** Long chuẩn bị môi trường CPU, mô tả đầu vào và đầu ra, tổ chức công việc theo PCAM và xây dựng phiên bản thử nghiệm bằng Python. Long chuẩn bị dữ liệu mẫu, kiểm tra kết quả, tổng hợp số liệu và lập biểu đồ của phiên bản này.

| Công việc | Commit |
|---|---|
| Xác định yêu cầu, thiết kế và chuẩn bị dữ liệu mẫu | `c5bd4b0`, `3059e3a`, `b5fd29e` |
| Xây dựng bản thử nghiệm, kiểm thử và đối chiếu kết quả | `c94cab2`, `01e04c4`, `47d08b2`, `9b44f81` |
| Lập kế hoạch đo, tổng hợp số liệu và trình bày kết quả | `6d50c1d`, `87bf396`, `cb280fa`, `8038442` |
| Rà soát nguồn tham khảo và hồ sơ sử dụng AI | `e0d2577`, `e989c33`, `c9ae96e` |
| Chuẩn bị, chỉnh sửa slide A2 và tài liệu luyện thuyết trình | `83e69fe`, `b6483dd`, `94cb6ca` |

**Bài A2 – Hoàn thiện hồ sơ.** Khi nhóm chuyển sang C++/OpenMP, Long rà soát lại lịch sử thay đổi, cập nhật hồ sơ sử dụng AI và điều chỉnh nội dung trình bày theo phiên bản mới. Các bảng và biểu đồ của bản Python thuộc giai đoạn thử nghiệm trước đó. Báo cáo cuối kỳ sử dụng kết quả OpenMP cho A2.

## 3. Căn cứ đối chiếu

- [Nhánh A1 và hồ sơ thực nghiệm](https://github.com/hoangphan101004-coder/TTSS/tree/feat/tich-vo-huong-cpu-gpu/A1_v2)
- [Lịch sử công việc A2 trên CPU](https://github.com/hoangphan101004-coder/TTSS/commits/feat/long-cpu/)
- Mỗi thành viên chịu trách nhiệm giải thích phần việc được phân công. Hoàng sử dụng ChatGPT Work Mode và Codex trong A1. Long ghi nhận sử dụng Claude trong quá trình chuẩn bị tài liệu A2. Chi tiết được ghi trong `AI_USAGE.md` của từng bài.
