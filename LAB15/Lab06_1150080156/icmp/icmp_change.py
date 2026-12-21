from pathlib import Path
from scapy.all import ICMP, IP, Raw, rdpcap, wrpcap

BASE = Path(__file__).resolve().parent
ORIG_PCAP = BASE / "icmp_original.pcap"
MOD_PCAP = BASE / "icmp_modified.pcap"


def load_or_create_packet():
    if ORIG_PCAP.exists():
        pkts = rdpcap(str(ORIG_PCAP))
        for p in pkts:
            if p.haslayer(IP) and p.haslayer(ICMP) and p[ICMP].type == 8:
                return "Captured PCAP (icmp_original.pcap)", p
    offline_pkt = IP(src="127.0.0.1", dst="127.0.0.1") / ICMP(type=8, id=1, seq=1) / Raw(load=b"LAB6")
    return "Offline RAM packet (no icmp_original.pcap)", offline_pkt


def main():
    source, orig = load_or_create_packet()
    orig_payload = bytes(orig[Raw].load) if orig.haslayer(Raw) else b""

    modified = orig[IP].copy()
    if modified.haslayer(Raw):
        modified[Raw].load = b"LAB6_MODIFIED"
    else:
        modified = modified / Raw(load=b"LAB6_MODIFIED")

    del modified[IP].len
    del modified[IP].chksum
    del modified[ICMP].chksum
    rebuilt = IP(bytes(modified))

    wrpcap(str(MOD_PCAP), [rebuilt])

    print("Source          :", source)
    print("Original payload:", orig_payload, f"({len(orig_payload)} bytes)")
    new_payload = bytes(rebuilt[Raw].load)
    print("Modified payload:", new_payload, f"({len(new_payload)} bytes)")
    print(f"IP len={rebuilt[IP].len} | IP chksum={hex(rebuilt[IP].chksum)} | ICMP chksum={hex(rebuilt[ICMP].chksum)}")
    print("Saved modified  :", MOD_PCAP)
    rebuilt.show()


if __name__ == "__main__":
    main()
