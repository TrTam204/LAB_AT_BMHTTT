DT015 | Đối chiếu thực nghiệm ngày 13/12/2026
Mở thư mục evidence sau giải nén. Đọc linux.log, review.log, actual.log, validation.log, check.log và V1_original.log trước. view0, view1, view2 và view4 là ảnh ứng dụng cũ từ cùng bộ đầu vào. linux.png là ảnh hiển thị linux.log mới trong cửa sổ Qt. Đó là bản ghi lỗi đọc ACL và thử mode tệp tạm, không phải ảnh VM.
SHA256SUMS là bản kê tệp trước khi tái chạy. Kiểm tra bằng sha256sum -c SHA256SUMS trong thư mục evidence. Chạy lại trên một bản sao vì các tệp đầu ra được ghi mới. Môi trường đã dùng Python 3.12.16 Linux. requirements.txt chứa phụ thuộc tính toán. environment.txt ghi các gói có mặt, không phải yêu cầu cài tất cả.
python -m pip install -r requirements.txt
python review.py > review.log
python run.py > actual.log
python validate.py > validation.log
Trên Linux có libacl.so.1, phép thử riêng chỉ tác động tệp tạm mới tạo và tự xóa. Không chạy trên tệp có sẵn.
python linux_check.py > linux.log
Nếu cần xuất lại ảnh log, chạy từ thư mục cha của evidence với Python có PyQt5 và màn hình Qt. QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=1.5 python evidence/screenshot.py
check.py chỉ dùng trong thư mục riêng với hai tệp ZIP gốc DT015(1)(1).zip và tyaf020_supplemental_files (1)(1).zip. Không để thêm ZIP cùng tiền tố. V1_original.log là nhật ký giữa kỳ, không phải chạy lại. Không bao gồm dữ liệu định danh của phòng lab.
BPHAC v1, N. Farhadi, https://doi.org/10.5281/zenodo.21701530, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . events.csv giữ dữ liệu mô phỏng đã đổi tên. Các điểm và tổng hợp là đầu ra dẫn xuất. amazon_scores.csv là bản sao outputs/test_scores.csv từ DT015_Thuc_nghiem.zip, chỉ tính lại xếp hạng. Nguồn gốc Amazon Employee Access Challenge, OpenML 4135. Không so điểm liên nguồn.
Đối chiếu bản gốc DT015_Demo.zip bằng SHA-256
scores.csv 3b138d97f0e867db40a41cb68d1131bfb06ec684804877319b55f1feda17bf78
case_results.csv 7ad9a37c83c556b866aa8b18bffd02a1adac7f05e06f9cc967550303b9795709
Thời gian đo và ngày giờ thay đổi theo máy. Không có xác nhận kiểm toán đầu cuối trên Windows, Linux hoặc khắc phục ACL.
