# Danh mục nguồn dữ liệu & phân loại bằng chứng (DT015)

Thư mục nguồn chỉ đọc: `D:\A.monhoc\LAB_AT_BMHTTT\DT015\DT015_Minh_chung\evidence`

| Nhóm / Tệp nguồn | Loại bằng chứng | Nguồn gốc / Ghi chú |
| --- | --- | --- |
| `SHA256SUMS` | Kiểm tra toàn vẹn | Bản kê SHA-256 của 30 tệp trong thư mục `evidence` |
| `cases.csv`, `case_results.csv`, `review.py` | **Ca tự thiết kế** | 24 ca kiểm thử bảng quyết định ngoại tuyến; `verified` đã nhập trước, `plan` là đề nghị; 3 ca `08`, `16`, `19` là `UNKNOWN` (loại khỏi mẫu số TP, FP, FN, TN) |
| `linux.log`, `linux_check.py` | **Phép đo lại** | Kiểm tra bit mode tệp tạm (`0o644` → `0o400` → `0o644`) trên Linux 6.18.64 (`2026-12-13T06:45:24.359249+00:00`). Đọc ACL trả về `Operation not supported` ⇒ trạng thái ACL là **Chưa xác minh** |
| Windows (môi trường mới) | **Chưa đo** | Chưa có lần chạy mới trên Windows trong thư mục `evidence` |
| `freeze.json`, `val.csv`, `test.csv`, `scores.csv`, `runs.csv`, `events.csv`, `run.py`, `validate.py`, `validation.log`, `actual.log` | **Dữ liệu mô phỏng** | BPHAC v1, N. Farhadi, https://doi.org/10.5281/zenodo.21701530, giấy phép CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Tham số `w = 0.25` và ngân sách `20%` khóa từ tập val (ngày 15–21) |
| `amazon_scores.csv` | **Điểm lưu** | Bản sao `outputs/test_scores.csv` từ `DT015_Thuc_nghiem.zip` (nguồn gốc: Amazon Employee Access Challenge, OpenML 4135). Chưa huấn luyện lại; `truth = 1` là từ chối. Không so thứ hạng với BPHAC |
| `V1_original.log` | Nhật ký cũ | Nhật ký giữa kỳ, không phải lần chạy lại |

## Lưu ý bắt buộc
- Không lấy thời điểm chụp ảnh màn hình làm thời điểm chạy thực nghiệm.
- Không sửa `DT015_Bao_cao.docx`, `DT015_17_slide.pptx`, hay bất kỳ tệp nào trong `evidence`.
- Không đưa dữ liệu nhận dạng phòng lab vào giao diện hoặc ảnh chụp.
- Không dùng kết quả 21/21 trên tập ca tự thiết kế làm độ chính xác ngoài mẫu; chưa có xác nhận kiểm toán máy thật.
