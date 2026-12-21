import importlib
import os
import platform
import sys
from pathlib import Path

print("=== KIEM TRA MOI TRUONG LAB 6 ===")
print("Python :", sys.version.split()[0], "| Executable:", sys.executable)
print("OS     :", platform.platform())

packages = [
    ("scapy", "scapy"),
    ("requests", "requests"),
    ("psutil", "psutil"),
    ("python-telegram-bot", "telegram"),
]
for display, mod_name in packages:
    try:
        mod = importlib.import_module(mod_name)
        ver = getattr(mod, "__version__", "OK")
        print(f"[OK] {display:22s} : {ver}")
    except Exception as ex:
        print(f"[LOI] {display:21s} : {ex}")

npcap_dir = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "Npcap"
if npcap_dir.exists():
    print(f"[OK] Npcap                 : {npcap_dir}")
else:
    print(f"[!]  Npcap                 : Khong tim thay {npcap_dir}")

try:
    from scapy.all import conf, get_if_list
    ifaces = get_if_list()
    loopbacks = [i for i in ifaces if "loopback" in i.lower() or "npf_loopback" in i.lower()]
    if loopbacks:
        print(f"[OK] Loopback interface    : {loopbacks[0]}")
    else:
        print("[!]  Loopback interface    : Khong tim thay card loopback")
    route = conf.route.route("8.8.8.8")
    print(f"[i]  Default route         : iface={route[0]}, local_ip={route[1]}, gateway={route[2]}")
except Exception as ex:
    print(f"[!]  Scapy network check   : {ex}")
