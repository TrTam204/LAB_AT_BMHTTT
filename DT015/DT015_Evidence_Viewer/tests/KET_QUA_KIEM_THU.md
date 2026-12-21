# Kết quả kiểm thử đối chiếu DT015

- Thời điểm chạy kiểm thử (UTC): `2026-12-13T15:40:17.944695+00:00`
- Thư mục kiểm tra (chỉ đọc): `D:\A.monhoc\LAB_AT_BMHTTT\DT015\DT015_Minh_chung\evidence`
- Kết quả: **9/9 PASS**

| STT | Hạng mục kiểm thử | Trạng thái | Chi tiết thực tế |
| --- | --- | --- | --- |
| 1 | SHA-256 toàn bộ thư mục evidence | **PASS** | 30/30 tệp khớp SHA-256 |
| 2 | Quyền (M0/M1) & loại trừ UNKNOWN | **PASS** | 24 ca, UNKNOWN=['08', '16', '19'], mẫu số đã rõ=21, M0 sai 9 ca, M1 đúng 21/21 (trong tập tự thiết kế) |
| 3 | Linux log nguyên văn & ACL chưa xác minh | **PASS** | linux.log nguyên văn (9 dòng), ACL='Chưa xác minh', Windows='Chưa đo' |
| 4 | BPHAC chính (20%), 128 đổi dấu & bootstrap 7 ngày | **PASS** | K=4604, B1=173 (h=59,r=114), B3=172 (h=55,r=117), 128 đổi dấu p=1.0, bootstrap N=823543 CI=[-9.0, 6.0] ca/7 ngày |
| 5 | BPHAC phân tích bổ sung (15%) ẩn kiểm định chính | **PASS** | Ngân sách 15% ghi rõ 'Phân tích bổ sung (15% — ngoài ngân sách khóa 20%)', đã ẩn kiểm định chính |
| 6 | Amazon điểm lưu (20%) | **PASS** | N=6552, K=1311, B1 (logistic)=170, B3 (kết hợp phòng ban)=177 |
| 7 | Bản sao thiếu tệp amazon_scores.csv | **PASS** | Bản sao thiếu amazon_scores.csv → SHA256 báo MISSING_FILE, màn hình Amazon bị khóa, màn hình Quyền vẫn mở |
| 8 | Bản sao sửa băm linux.log | **PASS** | Bản sao sửa 1 dòng linux.log → màn hình Linux bị khóa và báo MISMATCH |
| 9 | Bản sao thiếu SHA256SUMS | **PASS** | Bản sao thiếu SHA256SUMS → khóa toàn bộ 4 màn hình dữ liệu |

> Ghi chú: Mọi con số được tính trực tiếp từ tệp nguồn trong `evidence`; các mốc đối chiếu chỉ dùng cho kiểm thử, không làm dữ liệu dự phòng.
