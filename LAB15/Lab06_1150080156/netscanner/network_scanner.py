import requests
from scapy.all import ARP, Ether, conf, srp


def get_vendor(mac: str) -> str:
    try:
        r = requests.get(f"https://api.macvendors.com/{mac}", timeout=5)
        if r.status_code == 200 and r.text.strip():
            return r.text.strip()
        return f"HTTP {r.status_code}"
    except Exception as ex:
        return f"Khong tra duoc ({ex})"


def main():
    iface, local_ip, gateway = conf.route.route("8.8.8.8")
    print(f"Interface : {iface}")
    print(f"Local IP  : {local_ip}")
    print(f"Gateway   : {gateway}")
    if not gateway or gateway == "0.0.0.0":
        print("Khong xac dinh duoc Default Gateway.")
        return

    ans_confirm = input("Xac nhan mang rieng duoc phep gui ARP toi gateway? (y/n): ").strip().lower()
    if ans_confirm != "y":
        print("Da huy gui ARP.")
        return

    pkt = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=gateway)
    answered, _ = srp(pkt, iface=iface, timeout=3, verbose=False)
    if not answered:
        print("No ARP reply.")
        return

    _, recv = answered[0]
    gw_ip = recv.psrc
    gw_mac = recv.hwsrc
    print(f"ARP Reply -> IP: {gw_ip} | MAC: {gw_mac}")

    lookup = input("Tra hang MAC qua Internet? (y de tra, Enter de bo qua): ").strip().lower()
    if lookup == "y":
        print("Vendor    :", get_vendor(gw_mac))
    print("Goi y: chay 'arp -a' de doi chieu MAC gateway.")


if __name__ == "__main__":
    main()
