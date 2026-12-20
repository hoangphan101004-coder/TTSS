# A2 · Nghiên cứu tấn công từ điển trên dữ liệu tổng hợp

**Lập trình tính toán song song · Hồ sơ chung của Hoàng và Long**

Nhóm nghiên cứu cách mô tả và đánh giá tính toán song song trên CPU và GPU trong phạm vi bài tập. Nhánh mặc định lưu phần GPU của Phan Huy Hoàng và mục lục hồ sơ chung. Long quản lý phần CPU trên nhánh riêng. Hai nhánh có chung commit ban đầu và chưa hợp nhất mã nguồn.

## Đọc theo từng phần

| Tài liệu | Nội dung |
| --- | --- |
| [Phân công và lịch sử](CONTRIBUTIONS.md) | Phạm vi trách nhiệm và mốc đóng góp của từng người |
| [CPU của Long](docs/cpu/README.md) | Môi trường, tài liệu thiết kế và mức độ kiểm chứng |
| [GPU của Hoàng](docs/PCAM.md) | Phân chia, trao đổi, gom việc và ánh xạ theo PCAM |
| [Kiểm chứng thực nghiệm](docs/evidence/README.md) | Bảng đếm, biểu đồ và cách đối chiếu dữ liệu bằng Python |
| [Đánh giá chung](docs/DANH_GIA.md) | Ý nghĩa của các chỉ số và giới hạn khi so sánh hai máy |
| [Nguồn và giấy phép](THIRD_PARTY_NOTICES.md) | Nguồn tham khảo và thư viện của phần GPU |

## Kết quả đã đối chiếu

Hồ sơ GPU ghi nhận **56 kiểm thử đạt** ngày 06/12/2026. Phiên ngày 13/12 có **147 lượt đo chính thức** và **63 lượt làm nóng**. Bảng công khai giữ lại nhóm, giai đoạn và trạng thái kiểm tra của từng lượt. Chạy công cụ sau ở gốc kho để đối chiếu số lượt với bảng tổng hợp và thông tin phiên.

```powershell
python docs/evidence/check_counts.py
```

Hồ sơ CPU ghi nhận 17 kiểm thử đạt theo Long. Bảng kết quả CPU chưa có trong phiên bản đã đối chiếu. Nhóm chưa có đủ minh chứng công khai để kết luận mức tăng tốc giữa hai máy.
