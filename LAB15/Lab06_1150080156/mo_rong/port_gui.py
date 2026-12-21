import os
import socket
import tkinter as tk

TARGET = "127.0.0.1"
PORT = int(os.environ.get("LAB6_PORT", "8080"))
PORTS = [80, 443, PORT]


def check_port(port: int) -> str:
    try:
        with socket.create_connection((TARGET, port), timeout=1.0):
            return "OPEN"
    except ConnectionRefusedError:
        return "CLOSED (refused)"
    except OSError as exc:
        return f"UNKNOWN ({type(exc).__name__})"


def scan() -> None:
    out.delete("1.0", tk.END)
    for p in PORTS:
        status = check_port(p)
        out.insert(tk.END, f"{TARGET}:{p} -> {status}\n")
        root.update_idletasks()


root = tk.Tk()
root.title("Lab 6 - Port Scanner")
tk.Button(root, text="Quet", command=scan, width=16).pack(pady=8)
out = tk.Text(root, width=42, height=8)
out.pack(padx=10, pady=8)
root.mainloop()
