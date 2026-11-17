# LAB 10 (LAB 1): MÃ HÓA ĐỐI XỨNG CỔ ĐIỂN
**Học phần:** An toàn và Bảo mật Hệ thống Thông tin  
**Công nghệ sử dụng:** Java Swing (NetBeans GUI Builder) – Apache Maven – Microsoft SQL Server

## 1. Thông tin sinh viên
- **Họ và tên:** Nguyễn Hồ Trương Tam
- **MSSV:** 1150080156
- **Lớp:** 11CNPM2
- **GitHub:** [TrTam204](https://www.google.com/search?q=https://github.com/TrTam204)

## 2. Mục tiêu và Nội dung bài thực hành
Xây dựng ứng dụng desktop bằng **Java Swing (Maven)** cài đặt 6 thuật toán mã hóa đối xứng cổ điển, tích hợp lưu trữ lịch sử thao tác vào hệ quản trị cơ sở dữ liệu **Microsoft SQL Server** qua JDBC (`mssql-jdbc`) và thực hiện 3 kỹ thuật phân tích (tấn công) mật mã cổ điển:
1. **Bài 1.1 – Mật mã Caesar (`CaesarCipher`, `frm_Caesar`):** Mã hóa dịch chuyển theo modulo 26 với khóa nguyên $k$.
2. **Bài 1.2 – Mật mã Vigenère (`VigenereCipher`, `frm_Vigenere`):** Mã hóa đa bảng dùng từ khóa chữ cái lặp lại, giữ nguyên khoảng trắng/dấu câu và không làm tiến khóa.
3. **Bài 1.3 – Mật mã Rail Fence (`RailFenceCipher`, `frm_RailFence`):** Mã hóa hoán vị theo đường zíc-zắc trên $k$ hàng.
4. **Bài 1.4 – Mật mã Playfair (`PlayfairCipher`, `frm_Playfair`):** Mã hóa thay thế cặp chữ (digram) trên ma trận khóa $5 \times 5$ ($I/J$ chung ô, đệm $X/Q$).
5. **Bài 1.5 – Mật mã Hoán vị cột – Transposition (`TranspositionCipher`, `frm_Transposition`):** Mã hóa hoán vị cột theo khóa thứ tự đọc cột $1..m$.
6. **Bài 1.6 – Mật mã Autokey (`AutokeyCipher`, `frm_Autokey`):** Mã hóa dùng khóa mồi kết hợp chính các ký tự bản rõ để triệt tiêu tính chu kỳ của khóa.
7. **Bài nâng cao 01 – Chương trình tổng hợp & Lưu lịch sử SQL Server (`CipherTongHop`, `DbConfig`, `HistoryDao`, `frm_TongHop`, `frm_KetNoiSQL`, `frm_LichSu`):** Tích hợp cả 6 thuật toán trên một giao diện duy nhất, tự động gợi ý khóa mẫu và ghi/đọc lịch sử thao tác (`ENCRYPT`/`DECRYPT`) vào bảng `dbo.history` trong SQL Server (dùng `PreparedStatement` chống SQL Injection, mật khẩu nhập qua `JPasswordField` chỉ lưu trên RAM khi chạy).
8. **Bài nâng cao 02 – Phân tích (Tấn công) mật mã cổ điển (`AttackDemos`, `frm_TanCong`):** Cài đặt 3 kỹ thuật thám mã: Vét cạn 26 khóa Caesar chấm điểm tần suất tiếng Anh (Brute Force), Phân tích tần suất chữ cái (Frequency Analysis) và Tấn công biết trước bản rõ (Known Plaintext Attack) suy ra khóa Vigenère.

## 3. Môi trường cài đặt
- **JDK:** OpenJDK 17 / 21
- **IDE:** Apache NetBeans (phiên bản 20 trở lên)
- **Quản lý thư viện:** Apache Maven (`com.microsoft.sqlserver:mssql-jdbc:12.8.1.jre11`)
- **Cơ sở dữ liệu:** Microsoft SQL Server Express (`localhost\SQLEXPRESS`, bật giao thức TCP/IP tại cổng `14333`, chế độ xác thực Mixed Mode) & SQL Server Management Studio (SSMS)

> **Lưu ý bảo mật (Bước 2):** Tuyệt đối **không** đưa tệp tạo tài khoản có chứa mật khẩu SQL Server (`02_Tao_Login_MAU.sql`) hoặc tệp cấu hình cứng mật khẩu lên kho lưu trữ GitHub.

## 4. Hướng dẫn cài đặt và chạy chương trình
### Bước 1: Thiết lập Cơ sở dữ liệu SQL Server
1. Mở **SQL Server Configuration Manager**, bật giao thức **TCP/IP** cho instance `SQLEXPRESS`, đặt **TCP Port = `14333`** trong mục `IPAll` (xóa trống `TCP Dynamic Ports`) và khởi động lại dịch vụ SQL Server.
2. Mở **SSMS**, kết nối bằng quyền quản trị và chạy tệp `SQL/LAB10_Tao_CSDL_va_TruyVan.sql` (phần tạo CSDL) để khởi tạo database `LAB1_MaHoaCoDien` và bảng `dbo.history`.
3. Tạo login SQL Server Authentication cho môi trường thực hành cá nhân và cấp quyền `SELECT, INSERT, DELETE` trên bảng `dbo.history`.

### Bước 2: Biên dịch và chạy dự án trên Apache NetBeans
1. Mở **Apache NetBeans** → `File` → `Open Project...` → trỏ tới thư mục `LAB1_TuLam` (hoặc `LAB1_MaHoaCoDien`).
2. Nhấp phải vào tên dự án → chọn **Clean and Build (`Shift + F11`)** để Maven tải thư viện `mssql-jdbc` và biên dịch toàn bộ mã nguồn.
3. Nhấn **Run Project (`F6`)** để mở cửa sổ chính `frm_Menu`, từ đó mở từng form bài tập 1.1 – 1.6, form Chương trình tổng hợp, form Phân tích mật mã và form Kết nối SQL Server.

## 5. Bảng kết quả bộ dữ liệu kiểm thử bắt buộc
| Bài | Thuật toán | Plaintext | Key | Ciphertext đúng | Kết quả Giải mã (Decrypt) | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1.1** | Caesar | `HELLO` | `3` | `KHOOR` | `HELLO` | Đạt |
| **1.2** | Vigenère | `HELLO` | `KEY` | `RIJVS` | `HELLO` | Đạt |
| **1.3** | Rail Fence | `HELLO WORLD` | `3` | `HOREL OLLWD` | `HELLO WORLD` | Đạt |
| **1.4** | Playfair | `HELLOWORLD` | `KEYWORD` | `GYIZSCOKCFBU` | `HELXLOWORLDX` *(còn chữ X đệm)* | Đạt |
| **1.5** | Transposition | `BAOMAT` | `2,3,1` | `AAOTBM` | `BAOMAT` | Đạt |
| **1.6** | Autokey | `HELLO` | `KEY` | `RIJSS` | `HELLO` | Đạt |

## 6. Hạn chế của mật mã cổ điển và hướng khắc phục
- **Mật mã Caesar:** Không gian khóa cực nhỏ (chỉ 25 khóa dịch chuyển khác không), dễ dàng bị phá vỡ tức thì bằng vét cạn (Brute Force) hoặc phân tích tần suất.
- **Mật mã Vigenère:** Khóa lặp lại theo chu kỳ nên có thể bị xác định độ dài khóa qua kiểm định Kasiski/Friedman, sau đó quy về giải các mật mã Caesar trên từng cột hoặc dùng tấn công biết trước bản rõ (Known Plaintext).
- **Mật mã Rail Fence & Hoán vị cột (Transposition):** Chỉ thay đổi vị trí ký tự mà giữ nguyên tần suất xuất hiện của từng chữ cái trong bản rõ; không gian khóa nhỏ nên dễ bị thử sai và ghép cột.
- **Mật mã Playfair:** Dù mã hóa theo cặp chữ (digram) làm phẳng bớt tần suất chữ đơn, cấu trúc ma trận $5 \times 5$ (25 chữ cái) vẫn lộ phân bố tần suất cặp chữ và dễ bị khôi phục ma trận khi biết trước một đoạn bản rõ.
- **Mật mã Autokey:** Khắc phục được tính chu kỳ của khóa Vigenère nhưng vì chính bản rõ được nối vào dòng khóa nên kẻ tấn công có thể dò các từ tiếng Anh thông dụng (`THE`, `AND`, ...) hoặc dùng cặp bản rõ/bản mã biết trước để khôi phục khóa mồi.
- **Kết luận:** Các thuật toán cổ điển chỉ phù hợp cho mục đích học tập nguyên lý thay thế (Substitution) và hoán vị (Transposition). Trong thực tế bảo mật hiện đại, cần sử dụng các chuẩn mã hóa đối xứng hiện đại như **AES (Advanced Encryption Standard)** kết hợp chế độ xác thực như **AES-GCM**.
