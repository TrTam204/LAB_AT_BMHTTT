# LAB 12 – Mã hóa khóa công khai (LAB 3 giáo trình)

Project `LAB3_MaHoaKhoaCongKhai`, package `week_03`, Java 17+, Maven, Java Swing, SQL Server JDBC. Cài đặt độc lập dựa trên PDF hướng dẫn và báo cáo mẫu. Hai repository GitHub được cung cấp không truy cập được khi thực hiện.

## 1. Chạy trên Windows/NetBeans
1. Cài JDK 17 hoặc 21, Apache NetBeans và SQL Server Express + SSMS. Giải nén thư mục này.
2. NetBeans > File > Open Project > chọn thư mục chứa `pom.xml`. Clean and Build (Shift+F11), rồi Run Project (F6). Nếu NetBeans hỏi Main Class, chọn `week_03.frm_Menu`.
3. Chạy `RSADemo.java` bằng Run File (Shift+F6) để kiểm tra cả hai kích thước khóa, hoặc terminal: `mvn compile exec:java -Dexec.mainClass=week_03.RSADemo -Dexec.args=2048` (đổi thành 3072).
4. Chạy kiểm thử: `mvn test-compile exec:java -Dexec.mainClass=week_03.SelfTest -Dexec.classpathScope=test`.

Các form là Java Swing dựng bằng mã nguồn (không có `.form` của GUI Builder; tab Design kéo-thả không dùng được). Giao diện có thể chạy và chỉnh sửa trong Source. Tên lớp, package và chức năng chính theo tài liệu.

## 2. SQL Server
- SQL Server Configuration Manager > SQL Server Network Configuration > Protocols for SQLEXPRESS: bật TCP/IP; IPAll: xóa TCP Dynamic Ports, đặt TCP Port 14333; restart SQL Server.
- Trong SSMS, đăng nhập Windows Authentication bằng tài khoản có quyền quản trị. Bật Mixed Mode (Server Properties > Security > SQL Server and Windows Authentication mode), restart dịch vụ.
- Chạy `03_SQL_SERVER/01_Tao_CSDL.sql` (F5). Tạo SQL login `lab3_user` ở Security > Logins > New Login, tự chọn mật khẩu mạnh dùng riêng cho lab. Chạy `02_Tao_TaiKhoan_LAB.sql` để cấp SELECT/INSERT đúng bảng. Không lưu mật khẩu vào code/ảnh.
- Kiểm tra SSMS bằng SQL Server Authentication: `127.0.0.1,14333`, login `lab3_user`, mật khẩu vừa đặt. Chỉ tin cậy chứng chỉ tự ký trên máy thực hành.
- Trong menu Java, mở SQL Server: host `127.0.0.1`, port `14333`, database `LAB3_MaHoaKhoaCongKhai`, user `lab3_user`, nhập mật khẩu, Test Connection. Chương trình chỉ báo kết nối thành công sau khi kiểm tra quyền SELECT/INSERT. Chức năng mật mã vẫn dùng được nếu chưa kết nối nhưng không ghi lịch sử.
- Sau khi kết nối, chạy lại Encrypt/Decrypt/Sign/Verify, kể cả các ca thất bại; mở Lịch sử thao tác > Làm mới. Trong SSMS chạy `03_KiemTra_LichSu.sql` để chụp bảng kết quả và thống kê. Không chèn bản ghi giả.

## 3. Thực nghiệm và ảnh cần chụp trên máy của bạn
| Bài | Thao tác | Kết quả cần kiểm tra |
|---|---|---|
| 3.1 | Run RSADemo cả 2048/3072 | HELLO RSA, 256/384 byte, giới hạn 190/318 byte, thời gian thực tế |
| 3.2 | Generate Keys > Encrypt 2 lần > Decrypt | Hai Base64 khác nhau; HELLO RSA |
| 3.3 | Generate > Encrypt > Decrypt > Save Keys (mật khẩu tự đặt) > Generate > Decrypt > Load Keys > Decrypt | HELLO ECC; sai khóa thất bại; nạp lại khóa thành công |
| 3.4 | Generate > Dữ liệu mẫu > Encrypt > Decrypt > Sửa bản mã > Decrypt | 1640 ký tự được khôi phục; sửa bit khiến GCM thất bại |
| 3.5 | Generate > Sign > Verify > đổi A thành B > Verify > đổi lại A > Generate > Verify | VALID, INVALID, INVALID |
| SQL | Test Connection > thao tác mật mã > Lịch sử > chạy SQL thống kê | Bản ghi thực tế, trạng thái đúng |

Thư mục EVIDENCE có output thực từ Java 21 biên dịch đích Java 17 và ảnh chụp Swing chạy trên màn hình ảo Linux. Không phải ảnh NetBeans/SSMS trên máy sinh viên. Không có SQL Server, Maven hoặc JDBC driver đã cài trong môi trường kiểm thử, nên chưa xác nhận Maven build, kết nối JDBC và truy vấn SSMS. File SelfTest chạy trực tiếp bằng javac/java; SwingEvidence gọi handler thực, không kiểm thử hộp thoại chọn tệp bằng chuột. Mọi ảnh và số đo cần chụp/đo lại trên máy của bạn khi nộp bài.

## 4. Các quyết định kỹ thuật
- RSA-OAEP SHA-256 và MGF1-SHA256 được đặt tường minh; giới hạn theo byte UTF-8, không phải ký tự.
- ECC kiểu ECIES: khóa tạm P-256 mỗi lần, ECDH + HKDF-SHA256 với salt 16 byte, AES-GCM nonce 12 byte/tag 16 byte. Gói ECC thêm trường độ dài khóa công khai tạm 4 byte thay vì giả định DER luôn có cùng kích thước.
- RSA-AES: RSA-2048 bọc khóa AES 32 byte, nonce 12 byte, ciphertext và tag GCM. Không giải mã khi tag sai.
- ECDSA SHA256withECDSA; ký bằng khóa riêng, xác minh bằng khóa công khai. Chữ ký không cung cấp tính bí mật và cần tin cậy khóa công khai.
- Tệp `.labkey` có header LAB3-KEY-V1, salt/nonce và payload mã hóa bằng PBKDF2-HMAC-SHA256 (600000 vòng) + AES-256-GCM. Đây là định dạng riêng, không tương thích tệp PUBLIC/PRIVATE dạng rõ của PDF. Không nộp tệp khóa riêng hoặc mật khẩu. Xuất khóa công khai riêng nếu cần.
- History chỉ lưu thuật toán, thao tác, độ dài byte, Success, thời gian. Với giải mã, độ dài là số byte bản mã sau giải Base64 (0 nếu Base64 không hợp lệ); với ký/xác minh là số byte thông điệp. JDBC PreparedStatement; không lưu dữ liệu gốc, bản mã, chữ ký hoặc khóa.
