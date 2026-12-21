import os
from scapy.all import IP, TCP, get_if_list, sniff

PORT = int(os.environ.get("LAB6_PORT", "8080"))


def find_loopback():
    for iface in get_if_list():
        low = iface.lower()
        if "loopback" in low or "npf_loopback" in low:
            return iface
    return None


def show_packet(pkt):
    if pkt.haslayer(IP) and pkt.haslayer(TCP):
        ip = pkt[IP]
        tcp = pkt[TCP]
        print(f"{ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport} | Flags={tcp.flags} | Len={len(pkt)}")


def main():
    lo = find_loopback()
    if not lo:
        print("Khong tim thay card Loopback (kiem tra Npcap).")
        return
    print(f"Interface: {lo}")
    print(f"Listening for local TCP {PORT} (30 seconds)...")
    sniff(
        iface=lo,
        filter=f"tcp port {PORT}",
        prn=show_packet,
        count=20,
        timeout=30,
        store=False,
    )
    print("Capture finished.")


if __name__ == "__main__":
    main()
