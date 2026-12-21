import os
import socket

HOST = "127.0.0.1"
LAB6_PORT = int(os.environ.get("LAB6_PORT", "8080"))
PORTS = [80, 443, LAB6_PORT]


def check_port(host: str, port: int, timeout: float = 3.0) -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return "OPEN"
        except ConnectionRefusedError:
            return "CLOSED (refused)"
        except Exception as ex:
            return f"UNKNOWN ({type(ex).__name__})"


if __name__ == "__main__":
    print(f"Scanning {HOST} on ports {PORTS}...")
    for p in PORTS:
        print(f"  {HOST}:{p:<5d} -> {check_port(HOST, p)}")
