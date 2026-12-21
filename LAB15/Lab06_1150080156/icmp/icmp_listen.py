from pathlib import Path
from scapy.all import ICMP, IP, get_if_list, sniff, wrpcap

OUTPUT = Path(__file__).resolve().parent / "icmp_original.pcap"


def find_loopback():
    for iface in get_if_list():
        low = iface.lower()
        if "loopback" in low or "npf_loopback" in low:
            return iface
    return None


def main():
    lo = find_loopback()
    if not lo:
        print("Khong tim thay card Loopback (kiem tra Npcap).")
        return

    if OUTPUT.exists():
        OUTPUT.unlink()

    captured_requests = []

    def handle(pkt):
        if pkt.haslayer(IP) and pkt.haslayer(ICMP):
            ic = pkt[ICMP]
            ip = pkt[IP]
            print(f"{ip.src} -> {ip.dst} | Type={ic.type} Code={ic.code} ID={ic.id} Seq={ic.seq}")
            if ic.type == 8:
                captured_requests.append(pkt)

    print(f"Interface: {lo}")
    print("Waiting for local ping (127.0.0.1) for 30 seconds...")
    sniff(iface=lo, filter="icmp", prn=handle, count=6, timeout=30, store=False)

    if not captured_requests:
        print("No echo request captured.")
        return

    wrpcap(str(OUTPUT), captured_requests)
    print(f"Saved: {OUTPUT} ({len(captured_requests)} echo request(s))")


if __name__ == "__main__":
    main()
