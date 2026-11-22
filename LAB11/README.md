# LAB 11 (LAB 2) – MÃ HÓA ĐỐI XỨNG HIỆN ĐẠI

## 1. Thông tin sinh viên

* **Họ và tên:** Nguyễn Hồ Trường Tam\_**MSSV:** 1150080156

* **Lớp :** 11CNPM2

## 2. Môi trường triển khai

* **Ngôn ngữ & IDE:** Java JDK 17+, Apache NetBeans (Maven), Java Swing GUI Builder.

* **Thư viện Java (`pom.xml`):** `mssql-jdbc` (`12.8.1.jre11`) kết nối SQL Server, `bcprov-jdk18on` (`1.78.1`, BouncyCastle) cho thuật toán Twofish.

* **Cơ sở dữ liệu:** Microsoft SQL Server Express + SSMS (TCP/IP cổng `14333`, cơ sở dữ liệu `LAB2_MaHoaHienDai`, 2 bảng `dbo.app_users` và `dbo.crypto_history`).

* **Python:** Python 3.10+, thư viện `cryptography` và giao diện `Tkinter` (`LAB2_Python/aes_cbc_gui.py`).

## 3. Hướng dẫn dựng và chạy chương trình

1. **Khởi tạo cơ sở dữ liệu SQL Server:**

   * Mở SSMS, tạo cơ sở dữ liệu `LAB2_MaHoaHienDai` cùng 2 bảng `dbo.app_users`, `dbo.crypto_history` và chạy tệp `LAB2_MaHoaHienDai/lab2.sql` để tạo tài khoản `lab2_user` (chỉ cấp quyền `db_datareader` và `db_datawriter`).

   * Đảm bảo SQL Server Configuration Manager đã bật TCP/IP trên cổng cố định `14333` và bật Mixed Mode Authentication.

2. **Chạy chương trình Java Swing (`LAB2_MaHoaHienDai`):**

   * Mở dự án Maven `LAB2_MaHoaHienDai` trong Apache NetBeans.

   * Nhấn **Clean and Build (`Shift + F11`)** để tải thư viện `mssql-jdbc` và `bcprov-jdk18on`, sau đó nhấn **Run Project (`F6`)** để mở cửa sổ chính `frm_Menu`.

   * Mở **Kết nối SQL Server** nhập thông tin máy chủ `127.0.0.1`, cổng `14333`, database `LAB2_MaHoaHienDai`, user `lab2_user` và mật khẩu để kiểm thử các bài `2.1 DES`, `2.2 TripleDES`, `2.3 AES + Login`, `2.4 RC4`, `2.5 Twofish`, `2.6 AES-CTR` và xem lịch sử trên `frm_LichSu`.

3. **Chạy chương trình Python Tkinter (`LAB2_Python`):**

   * Cài thư viện mã hóa: `py -m pip install cryptography`

   * Chạy tự kiểm thử: `py aes_cbc_gui.py --self-test` (kết quả: `SELF-TEST OK`).

   * Chạy giao diện đồ họa: `py aes_cbc_gui.py` (tạo khóa 256-bit, tạo IV 128-bit, mã hóa/giải mã AES-256-CBC và lưu/mở tệp).

## 4. Lưu ý bảo mật và hạn chế

* **Không lưu mật khẩu trong mã nguồn:** Mật khẩu SQL Server được nhập trực tiếp trên `frm_KetNoiSQL` (kiểu `char[]` lưu tạm trong RAM); mật khẩu người dùng trên `frm_AES` được băm bằng `PBKDF2-HMAC-SHA256` (120.000 vòng) kèm `salt` ngẫu nhiên 16 byte trước khi lưu vào `dbo.app_users`.

* **Phạm vi thuật toán:** Các thuật toán cũ (`DES`, `TripleDES`, `RC4`) chỉ dùng cho mục đích học tập và đối chiếu; ứng dụng thực tế ưu tiên `AES-256-GCM` có thẻ xác thực chống sửa đổi bản mã (`AEADBadTagException`).

* **Lưu tệp an toàn:** Tệp xuất ra cho Twofish, AES-CTR và AES-CBC chỉ lưu `IV`/`Nonce` kèm bản mã Base64, tuyệt đối không lưu khóa (`Key`) chung tệp với bản mã.