# LAB 15 (Lab 6) – An toàn mạng và giám sát hệ thống

**Nguyễn Hồ Trường Tam** · MSSV 1150080156 · Lớp 11\_DH\_CNPM2  


## Môi trường và cài đặt

Windows 11, Python 3.12.10, VS Code và Npcap. Sau khi cài Python 3.12 và [Npcap](https://npcap.com/), mở PowerShell tại thư mục `LAB15` và chạy lần lượt các lệnh sau.

```powershell
cd .\\Lab06\_1150080156
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe .\\kiem\_tra\_moi\_truong.py
```

Kiểm tra Scapy, requests, psutil, python-telegram-bot, Npcap và loopback đều hiện `\[OK]`. Để thử web server, chạy lệnh sau rồi mở http://127.0.0.1:8080/admin. Nhấn `Ctrl+C` để dừng.

```powershell
.\\.venv\\Scripts\\python.exe .\\webserver\\webserver-html.py
```

## Khó khăn khi thực hành

* PowerShell ở thư mục người dùng, gọi `.\\.venv\\Scripts\\python.exe` thì máy báo không tìm thấy. Dùng đường dẫn đầy đủ đến Python trong môi trường ảo để chạy lại.
* Scapy chọn card mạng ảo làm tuyến mặc định. Kiểm tra IP của Wi-Fi rồi dùng `arp -a -N 192.168.1.35` để xem đúng bảng ARP trên máy.
* Ban đầu ổ đĩa báo 95,7% nhưng nhật ký chỉ ghi 66,2%. Kiểm tra lại thì lệnh đầu đo ổ C, còn chương trình lấy ổ D là nơi mở PowerShell để chạy bài.

Phần Telegram chỉ thử tạo bản tin ngoại tuyến, chưa kiểm tra gửi và nhận tin thật.

