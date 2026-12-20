# Thiết kế A1 v2

Đầu vào gồm hai mảng float32 hữu hạn, liên tục, một chiều, cùng N. Từng toán hạng được chuyển sang double trước phép nhân. N = 0 trả về 0. Bộ đo dùng N dương.

| PCAM | CPU C++/OpenMP đã chạy | GPU đã chạy |
|---|---|---|
| Phân chia | Luồng t nhận đoạn nửa mở từ ⌊tN/p⌋ đến ⌊(t+1)N/p⌋ với p thực tế | Luồng t nhận t+kW < N, W=L×G |
| Trao đổi | Biến tổng riêng, reduction khi ra khỏi vùng song song | Ghi 8N byte, nhận 8G byte và gộp bằng math.fsum |
| Gom việc | Một lượt đọc, không lưu mảng tích | Mỗi luồng cộng riêng trước log₂L tầng giảm theo cây |
| Ánh xạ | Đã đo p=1,2,4,8,14. Ghi số luồng thực, không giả định gắn lõi | L=32,64,128,256 và G=1,8,32,64 trên GPU được chọn |

Với N=10 và p=3, các đoạn CPU là [0,3), [3,6), [6,10). Với W=8, luồng 0 nhận 0 và 8, luồng 1 nhận 1 và 9, các luồng còn lại nhận đúng một phần tử. Phép chia có dư cho W xác định duy nhất luồng sở hữu.

Mỗi tầng chỉ nửa dưới ghi và nửa trên được đọc. Tất cả luồng kể cả luồng không có dữ liệu đều qua barrier. Chỉ luồng 0 ghi kết quả nhóm. Không chờ giữa các nhóm. Vùng quản lý tài nguyên thu hồi buffer và event khi thành công hoặc khi có lỗi. Bộ đếm đối tượng không đo bộ nhớ nội bộ của driver.

Mẫu chính dùng số nguyên từ −16 đến 16 chia 16. Tích nguyên có trị tuyệt đối tối đa 256, tổng tham chiếu dùng int64 rồi chia 256. Với N cho phép, tổng trung gian chính xác trong double. Khi dữ liệu thực có độ lớn chênh lệch, thứ tự cộng có thể làm kết quả thay đổi. Ví dụ [2^54,1,−2^54] nhân vectơ toàn 1 cho tổng toán học 1, vòng lặp tuần tự cho 0 và cây 32 luồng một nhóm cho 1.

Thời gian tổng bắt đầu khi mảng đã kiểm tra nằm trên RAM, gồm cấp phát, truyền, kernel, lấy kết quả, gộp, profiling và thu hồi. Sinh dữ liệu, kiểm tra, ghi CSV và khởi tạo phiên ở ngoài. Không cộng trung vị thành phần để suy ra trung vị tổng.

Với OpenMP, dùng S(p)=T_OpenMP(1)/T_OpenMP(p) và E(p)=S(p)/p, với thời gian trung vị ở N cố định. So CPU tuần tự với GPU riêng. Không quy đổi số nhóm hoặc số work-item thành lõi GPU.
