# Lab 4 · Diffie–Hellman và TCP Socket

**Sinh viên** Nguyễn Hồ Trường Tam · **MSSV** 1150080156

Dự án Maven `vn.edu.lab:LAB4_DHSocket:1.0-SNAPSHOT` dùng Java 17, UTF-8, package `week_04` và trình điều khiển Microsoft JDBC `12.8.1.jre11`. Lớp chạy chính là `week_04.frm_Menu`.

## Build và mở chương trình

Mở `C:\BaoMat\LAB4_DHSocket` bằng **File → Open Project** trong NetBeans. Chọn Clean and Build rồi Run Project (F6). Menu và bảy form chức năng đều có tệp Java và `.form` cùng tên. Trên máy kiểm thử, chưa xác minh tab Design trong NetBeans.

Máy này có Maven tại `D:\maven\apache-maven-3.9.9\bin\mvn.cmd`. Trong PowerShell, chạy các lệnh dưới đây từ thư mục dự án. Có thể thay đường dẫn Maven bằng `mvn` nếu Maven có trong PATH.

```powershell
$env:JAVA_HOME = 'C:\Program Files\Java\jdk-17'
& 'D:\maven\apache-maven-3.9.9\bin\mvn.cmd' clean package
$jdbc = Join-Path $env:USERPROFILE '.m2\repository\com\microsoft\sqlserver\mssql-jdbc\12.8.1.jre11\mssql-jdbc-12.8.1.jre11.jar'
java -cp "target/classes;$jdbc" week_04.frm_Menu
```

Để chạy CLI, dùng hai cửa sổ PowerShell và dừng Swing Server trước nếu đang dùng cổng 12345. Đặt UTF-8 trong hai cửa sổ để hiển thị tiếng Việt.

```powershell
chcp 65001
java '-Dfile.encoding=UTF-8' -cp target/classes week_04.socket_Server 12345
```

```powershell
chcp 65001
java '-Dfile.encoding=UTF-8' -cp target/classes week_04.socket_Client 127.0.0.1 12345
```

Mỗi dòng nhập của Client là một thông điệp. Gõ `exit` để đóng Client rồi chạy lại để tạo phiên mới. Nhấn Ctrl+C ở cửa sổ Server để dừng.

## Bài 4.1 · Alice, Bob, DESCS

1. Mở Alice và Bob từ menu. Bấm **Alice's Key Generate** rồi **Bob's Key Generate**. Alice tạo DH 2048 bit. Bob lấy cùng tham số công khai `p, g` từ `A.pub` để tạo cặp khóa riêng của mình.
2. Bấm **Bob's Key Display** ở Alice và **Alice's Key Display** ở Bob. Alice tính \(B^a \bmod p\) bằng khóa riêng `a`. Bob tính \(A^b \bmod p\) bằng khóa riêng `b`. Bấm **Make Secret Key** ở cả hai rồi so sánh giá trị và 16 ký tự HEX của fingerprint SHA-256.
3. Bấm **Encrypt Secret Key** ở cả hai. Ứng dụng lấy 8 byte đầu của `SHA-256("LAB4-DES" || shared secret)`, ghi HEX vào `data_lab4/A.txt` và `data_lab4/B.txt`. Hai tệp `.pub` chứa khóa công khai X.509 dạng Base64. Khóa riêng và bí mật chung chỉ nằm trong bộ nhớ của form.
4. Mở DESCS. Bấm **Open Alice's Key**, nhập bản rõ tiếng Việt và bấm **Encrypt**. Sau đó xóa ô Plaintext, bấm **Open Bob's Key** rồi **Decrypt**. Bản mã là Base64 của IV ngẫu nhiên 8 byte nối với bản mã DES/CBC/PKCS5Padding. **Save to File** và **Open File** xử lý tệp bản mã UTF-8.
5. Sau mỗi lần sinh lại khóa, thực hiện lại đầy đủ các bước trên cả hai form để các tệp DES cùng thuộc một lần trao đổi.

## Bài 4.2 · TCP và AES-GCM

Mở **4.2 Socket Server** và bấm **Start**. Mở **4.2 Socket Client** và bấm **Connect** tới `127.0.0.1:12345`. So sánh fingerprint khóa AES trên hai cửa sổ. Nhập nội dung, bấm **Send to Server** rồi xem bản mã tại Client và bản mã cùng bản rõ tại Server. Thử **Disconnect → Connect** và so sánh fingerprint của phiên mới với phiên trước.

Server gửi khóa công khai trước. Client sinh khóa với cùng `p, g` và gửi lại khóa công khai của mình. Hai đầu lấy 16 byte đầu của `SHA-256("LAB4-AES" || shared secret)`. Dữ liệu được gửi bằng `writeUTF` và nhận bằng `readUTF`. Khung dữ liệu là Base64 của IV 12 byte, bản mã và tag 16 byte. Giới hạn là 16.000 byte bản rõ UTF-8. Server phục vụ một Client tại một thời điểm.

## SQL Server

SQL Server Express `localhost\SQLEXPRESS` đã chạy trên cổng TCP 14333. Cơ sở dữ liệu `LAB4_DHSocket` và tài khoản `lab4_user` đã được tạo trên máy kiểm thử. Có thể dùng mật khẩu mẫu ở trang 12 tài liệu Lab 4 cho tài khoản lab vừa tạo. Nhập mật khẩu vào ô **Password** trong form **Kết nối SQL Server**, bấm **Test Connection**, rồi thực hiện Bài 4.1 và 4.2 trong cùng tiến trình Swing. Chọn **Xem lịch sử** để xem tối đa 200 bản ghi mới nhất.

Khi thiết lập trên máy khác, dùng SSMS kết nối bằng tài khoản quản trị rồi chạy lần lượt `03_SQL_SERVER/01_Tao_CSDL.sql` và `03_SQL_SERVER/02_Tao_User_SQL.sql`. Khi tạo login mới, điền mật khẩu riêng vào biến `@LabPassword` trong cửa sổ truy vấn. Script thiết lập không đặt lại mật khẩu của login đã tồn tại. Chạy `03_SQL_SERVER/03_Kiem_Tra.sql` để xem 20 sự kiện gần nhất, đếm sự kiện, kiểm tra cột và quyền. Máy chủ SQL phải cho phép SQL Server Authentication và lắng nghe TCP theo cấu hình của lab.

JDBC dùng `PreparedStatement`, `try-with-resources` và chỉ ghi tác nhân, mã thao tác, kết quả. Hai cột còn lại do SQL Server sinh. Lịch sử nhận các sự kiện Swing sau khi Test Connection thành công. Hai lớp CLI chạy ở tiến trình riêng và ghi ra terminal.

## Điều chỉnh từ mã mẫu

- **Stop** và đóng form đóng listener lẫn socket Client đang hoạt động. Đóng listener giải phóng `accept()`, đóng Client giải phóng `readUTF()` trong lúc bắt tay hoặc chờ dữ liệu.
- Kết nối và gửi phía Client, kết nối SQL, ghi lịch sử và tải bảng chạy ngoài luồng sự kiện Swing. Server có thời hạn cho bắt tay. Client có thời hạn cho kết nối TCP.
- Ứng dụng kiểm tra kích thước dữ liệu nhận theo cùng giới hạn 16.000 byte. Các sự kiện lịch sử dùng mã cố định, bỏ phần địa chỉ đối tác trong tên sự kiện.
- Các form dùng Swing Nimbus và GridBagLayout với tệp `.form`; màu sắc, nhãn và cách sắp xếp bám theo hình của tài liệu.

## Nhận xét bảo mật

Khóa công khai DH có thể chia sẻ. Khóa riêng thuộc từng bên và bí mật chung được tính độc lập ở hai bên. DH trong lab thiếu xác thực danh tính nên kẻ đứng giữa có thể thay khóa công khai và thiết lập hai khóa phiên riêng. So sánh fingerprint qua kênh đáng tin cậy, độc lập với kết nối đang kiểm tra. Fingerprint 64 bit rút gọn dùng để minh họa thao tác đối chiếu.

AES-GCM cung cấp bảo mật và kiểm tra tính toàn vẹn bằng tag với khóa phiên. Xác thực danh tính đối tác cần cơ chế riêng, chẳng hạn TLS hoặc trao đổi khóa có xác thực. DES đã lỗi thời và CBC trong bài chỉ minh họa mã hóa, giải mã và padding. Việc khóa sai dẫn đến lỗi padding có thể xảy ra nhưng CBC không cung cấp kiểm tra tính toàn vẹn. Các tệp khóa DES dạng rõ và giá trị bí mật hiện trên form dùng với dữ liệu thử nghiệm. Khi triển khai thực tế cần tránh lưu khóa dạng rõ và bảo vệ dữ liệu phiên. Tùy chọn JDBC tin cậy chứng chỉ tự ký phục vụ cấu hình SQL Server cục bộ của lab.

## Chạy lại kiểm thử

```powershell
javac -encoding UTF-8 -cp target/classes -d target/kiem_thu kiem_thu/KiemThuLab4.java
java '-Dfile.encoding=UTF-8' -cp "target/classes;target/kiem_thu;$jdbc" week_04.KiemThuLab4 --sql
python kiem_thu/kiem_thu_cli.py
```

Bộ thử Swing mở các cửa sổ thật và dùng cổng 12345. Chạy trên desktop đang mở, để cổng trống và nhập mật khẩu SQL khi được nhắc. Bỏ `--sql` để chạy phần mật mã và Swing Socket khi SQL Server chưa cấu hình. Các lần chạy với `--sql` tạo thêm sự kiện từ các nút của chương trình. Xem `TEST_REPORT.md`, `README_MINH_CHUNG.md` và các tệp trong `logs`.
