# DT015 • Kiểm toán quyền dư thừa trong Linux và Windows
Nguyễn Hồ Trường Tam • 1150080156 • 11_ĐHCNPM2

## Nội dung
- Bao_cao chứa báo cáo Word và PowerPoint. Chỉ nộp tệp DOCX lên Drive.
- BPHAC chứa chương trình chính thuc_nghiem.py, 24 ca, nguồn Liu và nhật ký BPHAC. Ba thư mục trong ket_qua là các lần chạy Windows hoàn chỉnh ngày 14/12/2026.
- SynthITD chứa hai CSV đầu vào, chương trình đối chiếu và kết quả. Thư mục này dùng chung thuc_nghiem.py ở BPHAC. Giữ hai thư mục cùng cấp.
- Minh_chung_ACL chứa hai bảng đối chiếu giữa kỳ. Hinh gồm logo 00, các hình 01–15 và phụ lục 16–17. Bang gồm bảng 01–20 và phụ lục 21–23.
- SHA256SUMS.txt là mã băm của bản đóng gói trước khi chạy lại. Giữ nguyên kiểu xuống dòng của tệp nguồn.

## Chạy trên Windows
Mở PowerShell tại thư mục DT015. Dùng Python 3.12 hoặc 3.13. Các lệnh sau không cần kích hoạt môi trường.
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe BPHAC\thuc_nghiem.py liu
.\.venv\Scripts\python.exe BPHAC\thuc_nghiem.py cases
.\.venv\Scripts\python.exe BPHAC\thuc_nghiem.py bphac
.\.venv\Scripts\python.exe SynthITD\doi_chieu.py
```
Nếu chỉ có Python 3.13, đổi -3.12 thành -3.13. Với bphac, nhập RUN ở từng điểm dừng, tổng cộng ba lần. Xem kết quả mới tại BPHAC/ket_qua. Chế độ liu đọc trực tiếp gói phụ lục gốc, không giải nén tệp ZIP trong BPHAC/nguon. Bản hiện tại dùng CSV cho BPHAC và đối chiếu SHA-256. Bản ghi Windows cũ có thêm kiểm tra MD5 của kho ZIP, không dùng MD5 để mã hóa.

Đo thời gian tùy chọn trong thư mục BPHAC
```powershell
Set-Location BPHAC
..\.venv\Scripts\python.exe measure4.py
Set-Location ..
```
Nhập RUN hai lần. Tệp t4.txt sẽ được ghi lại. log4 lưu phép đo Linux ngày 25/12/2026. Thư mục trung gian do phép đo tạo không phải lần chạy đầy đủ. Khi chạy lại SynthITD, val.csv, test.csv và permutation.csv sẽ được cập nhật. Ngày không có nhãn dương có thể phát sinh cảnh báo AP, quy ước là 0.

## Đối chiếu
- Liu có 36, 21, 22 và 13 quy trình tương ứng bốn ngưỡng. M1 cần 24 lượt xác minh, M2 cần 18, không đổi quyết định.
- BPHAC có 4.604 vị trí duyệt. B1 tìm 173, B4 tìm 202 trên 252 sự kiện, p = 0,0625. B4 là phân tích thăm dò.
- SynthITD có 1.784 vị trí duyệt. B1 và B4 cùng tìm 10/12 ca, p = 1. Chỉ giữ trọng số, ngân sách và giao thức. Lịch sử và IF được học lại cho chủ thể mới.

## Nguồn
Liu và cộng sự (2025), phụ lục A1 và B1, https://doi.org/10.1093/cybsec/tyaf020

N. Farhadi (2026), BPHAC v1, https://doi.org/10.5281/zenodo.21701530 . Giấy phép https://creativecommons.org/licenses/by/4.0/ . Dữ liệu CSV giải nén nguyên bản, hình và bảng là kết quả dẫn xuất.

A. Alaoui Mdaghri (2026), SynthITD, MIT, https://huggingface.co/datasets/VeryMadSoul/SynthITD/tree/9a40b2c492f85b3db0feec15c6672f7a3b0cbc65/cert . Dùng file.csv và labels.csv. Bản tech theo manifest có 60 người trong 60 ngày, lấy 28 ngày đầu. Ngày năm 2024 là mốc mô phỏng. Nhãn dương gồm precursor và malicious. README_nguon.md là mô tả gốc của tác giả, cách chạy DT015 theo hướng dẫn ở trên.
