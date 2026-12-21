# Hướng dẫn mở giao diện DT015 (ngoại tuyến, chỉ đọc)

## 1. Yêu cầu môi trường
- Python **3.10+** (chỉ dùng thư viện chuẩn, **không cần cài thêm gói** và **không cần Internet**).
- Trình duyệt web hiện đại (Chrome, Edge, Firefox) hỗ trợ màn hình **16:9 (1920 × 1080)**.

## 2. Cách mở nhanh trên Windows
Nhấp đúp vào tệp `mo_giao_dien.bat`, hoặc mở PowerShell tại thư mục `DT015_Evidence_Viewer` và chạy:

```powershell
python server.py --port 8715
```

Sau đó mở trình duyệt tại địa chỉ cục bộ: `http://127.0.0.1:8715/`

> Server chỉ bind vào `127.0.0.1` (máy cục bộ), mở thư mục `evidence` ở chế độ **chỉ đọc**, không gọi dịch vụ ngoài, không sửa tệp nguồn hay quyền hệ thống.

## 3. Mở trên một bản sao thư mục `evidence` khác (kiểm thử lỗi)
```powershell
python server.py --evidence "D:\duong_dan\ban_sao_evidence" --port 8716
```

Nếu thiếu `SHA256SUMS`, thiếu tệp, sai SHA-256, thiếu cột hoặc khóa nối (`id`, `log_id`) không duy nhất, giao diện sẽ **khóa phần liên quan** và hiển thị rõ tên tệp lỗi. Không dùng số mặc định hay dữ liệu dự phòng.

## 4. Điều hướng các màn hình
| Đường dẫn nhanh | Màn hình | Nguồn chính |
| --- | --- | --- |
| `/?view=tongquan` | Tổng quan & Xác minh SHA-256 | `SHA256SUMS`, `README.txt` |
| `/?view=quyen` | Quyền (M0 / M1), lọc OS/task, tách `UNKNOWN` | `cases.csv`, `case_results.csv` |
| `/?view=linux` | Nhật ký `linux.log` nguyên văn, trạng thái ACL | `linux.log`, `linux_check.py` |
| `/?view=bphac&budget=0.2` | BPHAC (mô phỏng), 128 đổi dấu & bootstrap 7 ngày | `freeze.json`, `val.csv`, `test.csv`, `scores.csv`, `runs.csv`, `events.csv` |
| `/?view=amazon&abudget=0.2` | Amazon (riêng, điểm lưu, chưa huấn luyện lại) | `amazon_scores.csv` |

## 5. Chạy lại kiểm thử đối chiếu
```powershell
python tests/test_evidence_viewer.py
```
Kết quả thực tế được ghi vào `tests/KET_QUA_KIEM_THU.md` và `tests/test_results.json`.

## 6. Chụp lại ảnh 1920 × 1080 và manifest
```powershell
python capture_screenshots.py
```
Ảnh PNG thực tế và `screenshots/manifest.json` được lưu tại `screenshots/`.
