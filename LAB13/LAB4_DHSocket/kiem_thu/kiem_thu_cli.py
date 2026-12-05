"""Chạy hai lớp CLI Java trong các tiến trình riêng, truyền UTF-8 thật."""
import os
import queue
import re
import subprocess
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAVA = Path(os.environ["JAVA_HOME"]) / "bin" / "java" if "JAVA_HOME" in os.environ else "java"
COMMAND = [str(JAVA), "-Dfile.encoding=UTF-8", "-cp", str(ROOT / "target" / "classes")]


def client(text):
    return subprocess.run(
        [*COMMAND, "week_04.socket_Client"],
        input=text, text=True, encoding="utf-8", capture_output=True, timeout=25, check=False
    )


def reader(pipe, inbox, lines):
    for line in pipe:
        lines.append(line)
        inbox.put(line)


def wait_line(inbox, token):
    while True:
        line = inbox.get(timeout=12)
        if token in line:
            return line


def fingerprint(line):
    return re.search(r"AES = ([0-9A-F]{16})", line).group(1)


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS", message)


def main():
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    failed = client("exit\n")
    (logs / "cli-refused.log").write_text(failed.stdout + failed.stderr, encoding="utf-8")
    check(failed.returncode == 1 and "Không kết nối được" in failed.stderr, "CLI Connection refused")
    inbox = queue.Queue()
    lines = []
    with subprocess.Popen(
        [*COMMAND, "week_04.socket_Server"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8"
    ) as server:
        output = threading.Thread(target=reader, args=(server.stdout, inbox, lines), daemon=True)
        output.start()
        try:
            wait_line(inbox, "12345")
            message = "Chào Server, đây là thông điệp tiếng Việt có dấu."
            first = client(message + "\nexit\n")
            (logs / "cli-client.log").write_text(first.stdout + first.stderr, encoding="utf-8")
            check(first.returncode == 0 and "Đã gửi ciphertext:" in first.stdout, "CLI Client gửi AES-GCM")
            check(fingerprint(wait_line(inbox, "vân tay khóa AES")) == fingerprint(first.stdout),
                  "CLI hai fingerprint trùng nhau")
            wait_line(inbox, "Plaintext : " + message)
            check(True, "CLI Server giải mã tiếng Việt")
            wait_line(inbox, "Client đã ngắt kết nối")

            too_long = "á" * 8001
            maximum = "á" * 8000
            second = client(too_long + "\n" + maximum + "\nPhiên thứ hai.\nexit\n")
            check(second.returncode == 0, "CLI kết nối lại")
            check("quá dài" in second.stderr and second.stdout.count("Đã gửi ciphertext:") == 2,
                  "CLI/Crypto từ chối 16002 byte và chấp nhận đúng 16000 byte UTF-8")
            second_fingerprint = fingerprint(wait_line(inbox, "vân tay khóa AES"))
            check(second_fingerprint == fingerprint(second.stdout) and second_fingerprint != fingerprint(first.stdout),
                  "CLI khóa mới sau kết nối lại")
            wait_line(inbox, "Plaintext : " + maximum)
            wait_line(inbox, "Plaintext : Phiên thứ hai.")
            (logs / "cli-client-reconnect.log").write_text(
                second.stdout + second.stderr, encoding="utf-8"
            )
        finally:
            server.terminate()
            server.wait(timeout=8)
            output.join(timeout=4)
            (logs / "cli-server.log").write_text("".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
