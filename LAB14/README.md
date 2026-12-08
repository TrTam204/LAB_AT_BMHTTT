# LAB 5 – Hàm băm, chứng chỉ số và BCrypt



**Nguyễn Hồ Trường Tam · 1150080156**  



Ứng dụng Java Swing cho phép băm văn bản UTF-8, xác minh nội dung tệp, tạo chứng chỉ X.509 và kiểm tra mật khẩu BCrypt. Các thao tác tính toán hoặc ghi SQL chạy bằng SwingWorker. Menu chính là week_05.frm_Menu.



## Mở và chạy



Giải nén nguyên thư mục. Từ PowerShell tại thư mục có pom.xml:



~~~powershell

.\07_SCRIPTS\check-environment.ps1

.\07_SCRIPTS\build.ps1

java -jar .\08_RELEASE\LAB5_HamBam.jar

~~~



Có thể chạy ngay JAR đã đóng gói bằng JDK 17. Giữ nguyên thư mục 08_RELEASE/lib bên cạnh JAR để Java nạp các dependency gốc, bao gồm các JAR Bouncy Castle có chữ ký. Lệnh Maven tương đương là \`mvn clean package\`; bản Maven tìm thấy trên máy ở D:\maven\apache-maven-3.9.9\bin\mvn.cmd. Trong NetBeans chọn File → Open Project → thư mục có pom.xml; F6 mở menu. Để sửa giao diện, mở frm_*.java và chọn Design. Cần giữ tệp .form cùng thư mục và cùng tên với Java.



## Cấu trúc



- src/main/java/week_05 chứa hàm băm, truy cập SQL, xử lý nền và 8 JFrame Form.

- src/test/java/week_05 chứa SelfTest, kiểm thử thực tế từ menu và công cụ kiểm tra chứng chỉ.

- 02_DU_LIEU_MAU gồm hai bản hợp đồng, sidecar UTF-8, vector đối chiếu và chứng chỉ công khai.

- 03_SQL_SERVER chứa script tạo database, tài khoản thực hành và truy vấn kiểm tra.

- 04_MINH_CHUNG chứa 53 ảnh, hướng dẫn đọc minh chứng và EVIDENCE_MANIFEST.csv.

- 05_BAO_CAO chứa báo cáo Word và PDF. Mở LAB5_1150080156_NguyenHoTruongTam.docx bằng Microsoft Word; khi chỉnh sửa dùng Ctrl+A, F9 để cập nhật trường.

- 06_LOGS lưu kết quả chạy trên Windows. 07_SCRIPTS chứa các lệnh PowerShell. 08_RELEASE chứa ứng dụng và thư viện.



## Kết nối SQL Server Express



Phiên bản thực hành dùng SQLEXPRESS, TCP 127.0.0.1:14333, Mixed Mode, SQL Server Management Studio hoặc sqlcmd. Kiểm tra dịch vụ bằng script môi trường. Nếu cổng khác, kiểm tra TCP/IP và TCP Port trong SQL Server Configuration Manager trước khi điền form. Dùng Windows Authentication cho bước tạo đối tượng, sau đó chuyển sang lab5_user. Các script tạo mới đối tượng khi còn thiếu và bảo toàn dữ liệu cũ.



~~~powershell

sqlcmd -S '.\SQLEXPRESS' -E -C -b -i .\03_SQL_SERVER\01_TAO_CSDL.sql

$cred = [pscredential]::new('lab5_user', (Read-Host 'Mật khẩu SQL thực hành' -AsSecureString))

$env:LabPassword = $cred.GetNetworkCredential().Password.Replace("'", "''")

try {

    sqlcmd -S '.\SQLEXPRESS' -E -C -b -i .\03_SQL_SERVER\02_TAO_TAI_KHOAN.sql

} finally { Remove-Item Env:LabPassword }

.\07_SCRIPTS\check-sql.ps1

~~~



Script 02 dùng biến SQLCMD LabPassword. Điền mật khẩu LAB đã được cấp tại lời nhắc. Nếu login đã tồn tại thì giữ nguyên mật khẩu hiện hành. Script 03 chạy bằng tài khoản LAB và trả dữ liệu ba bảng. Trong form Kết nối SQL Server giữ tham số mặc định, nhập mật khẩu rồi bấm Test Connection. Mật khẩu chỉ nằm trong bộ nhớ của tiến trình. trustServerCertificate=true thích hợp với máy LAB cục bộ. Trong triển khai thực tế cần kiểm tra chuỗi tin cậy và tên máy chủ.



## Các bài thực hành



1. **5.1 MD5** — nhập abc, abd, văn bản tiếng Việt hoặc để trống rồi chọn MD5 Hash. Đầu ra có 32 ký tự HEX.

2. **5.2 SHA** — chọn SHA Hash để xem đồng thời SHA-1, SHA-256, SHA-512. So sánh với vectors.tsv và Bảng 5.8 trong Word.

3. **5.3 File Hash** — trên một bản sao hopdong.txt, chọn Choose File → File Hash → Save Hash → Verify Hash. Đổi số tiền sang 90.000.000 đồng, giữ sidecar, xác minh lại. Khôi phục bằng cách sao chép lại đúng byte gốc.

4. **5.4 X.509** — Generate Certificate dùng DN trên form; Save Certificate lưu PEM công khai. Mở bản .crt bằng Windows hoặc chạy \`certutil -dump .\02_DU_LIEU_MAU\lab5_certificate.crt\`. Chương trình kiểm chữ ký và thời hạn. Chứng chỉ tự ký chỉ xác nhận tính nhất quán với khóa công khai của chính nó. Không cài vào kho Trusted Root.

5. **5.5 BCrypt** — Hash Password hai lần với cùng đầu vào. Verify Password xác thực với chuỗi trong ô kết quả. Nhập Username mới trước khi chọn Register SQL. Login SQL đọc PasswordHash và gọi checkpw. Cost 12, salt ngẫu nhiên, tối thiểu 8 ký tự. Giới hạn 72 byte UTF-8 là kiểm tra bổ sung so với đề.

6. **Lịch sử** — Xem lịch sử băm → Tải lại, tối đa 50 dòng theo Id giảm dần. HashHistory chỉ lưu giá trị băm văn bản/tệp; chứng chỉ lưu ở CertificateHistory và tài khoản nằm trong PasswordUsers.



## Kiểm thử và kết quả



~~~powershell

.\07_SCRIPTS\self-test.ps1

.\07_SCRIPTS\self-test.ps1 -Sql

certutil -hashfile .\02_DU_LIEU_MAU\hopdong.txt SHA256

java -cp "target/test-classes;08_RELEASE/LAB5_HamBam.jar;08_RELEASE/lib/*" week_05.VerifyCertificate

~~~



SelfTest mặc định chạy độc lập với SQL. Chế độ -Sql hỏi mật khẩu và tạo Username thử mới chứa dấu nháy để kiểm tra tham số JDBC, đăng ký trùng và đăng nhập. Mỗi lần chạy SQL sẽ thêm một tài khoản. Maven biên dịch các lớp kiểm thử; lệnh SelfTest thực thi các kiểm tra bên ngoài JUnit.



Build bằng JDK 17.0.12 và Maven 3.9.9 thành công. Các thư viện giữ nguyên phiên bản của đề: mssql-jdbc 12.8.1.jre11, bcprov-jdk18on và bcpkix-jdk18on 1.78.1, jbcrypt 0.4. bcutil-jdk18on là dependency bắc cầu.



Kết quả theo TEST_RESULTS.csv: **100 PASS, 0 FAIL, 1 SKIPPED**. JDBC và sqlcmd đã kết nối thật. HashHistory có 30 dòng, PasswordUsers có 3 dòng, CertificateHistory có 2 dòng tại thời điểm nghiệm thu. SHA-256 của tệp gốc là b4ec0e76b621ad4ac438ead1a74b56a6e9031f11ba59e92eb972d8792e68f21e. Vân tay SHA-256 của chứng chỉ đã lưu là 55bc0660a7d4392e38793e7f80dde16b58c8d7a27c51381c3db5610df2226250. Đối chiếu trong log bằng Id và fingerprint vì thời gian, serial và salt thay đổi khi chạy lại.



## Lỗi và giới hạn đã ghi nhận



- Maven nằm ngoài PATH; script build thử đường dẫn D:\maven nếu thiếu lệnh mvn. Lần tải thư viện đầu tiên cần kết nối Maven Central.

- Windows Authentication qua TCP ban đầu trả lỗi untrusted domain. Kết nối quản trị bằng tên instance cục bộ thành công. JDBC và SQL Login sử dụng TCP 14333.

- Không tìm thấy NetBeans trong PATH, danh sách cài đặt hoặc menu Start đã kiểm tra. Đã kiểm tra XML và handler cho cả 8 form, còn bước mở thực tế các tab Design. SQL được kiểm tra bằng sqlcmd và JDBC; bộ ảnh không sử dụng SSMS.

- MD5 và SHA-1 chỉ dùng đối chiếu trong bài về hàm băm vì đã có va chạm. Đối với mật khẩu, dùng BCrypt với salt và kiểm soát chi phí tính toán. Sidecar SHA-256 cần một nguồn tin cậy: người sửa được cả tệp và sidecar có thể thay cả hai giá trị.

