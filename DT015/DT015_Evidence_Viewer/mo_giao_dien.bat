@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Dang khoi dong DT015 | Giao dien xem bang chung ngoai tuyen...
start "" "http://127.0.0.1:8715/"
python server.py --port 8715
pause
