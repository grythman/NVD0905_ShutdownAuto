"""
Dahua NVD0905 - Wake-on-LAN (WoL) скрипт
Зорилго: 08:00 цагт төхөөрөмжийг сүлжээгээр асаах (magic packet илгээх)

АНХААР: Энэ нь зөвхөн төхөөрөмж дээр WoL (Wake-on-LAN) идэвхжсэн үед ажиллана.
        Зарим Dahua төхөөрөмж бүрэн унтарсан үед WoL дэмжихгүй байж болзошгүй.
        Эхлээд гараар туршиж, асаж байгаа эсэхийг шалгаарай.
"""

import socket
import time

# Төхөөрөмжийн MAC хаяг (ARP-аас автоматаар олсон)
MAC_ADDRESS = "F8-CE-07-9B-15-23"

# Broadcast хаяг ба порт.
# Дэд сүлжээгээр шууд илгээхэд тухайн сегментийн broadcast (.255) илүү найдвартай.
BROADCAST_IP = "192.168.12.255"
WOL_PORTS = (9, 7)  # WoL стандарт портууд


def build_magic_packet(mac: str) -> bytes:
    """MAC хаягаас magic packet (6xFF + MAC*16) үүсгэх."""
    clean = mac.replace("-", "").replace(":", "").replace(".", "").strip()
    if len(clean) != 12:
        raise ValueError(f"MAC хаяг буруу байна: {mac!r}")
    mac_bytes = bytes.fromhex(clean)
    return b"\xff" * 6 + mac_bytes * 16


def send_wol(mac: str, broadcast: str, ports=(9, 7), repeat: int = 3):
    packet = build_magic_packet(mac)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        for n in range(repeat):
            for port in ports:
                sock.sendto(packet, (broadcast, port))
                print(f"-> Magic packet илгээлээ ({broadcast}:{port}) [{n + 1}/{repeat}]")
            time.sleep(1)
    finally:
        sock.close()


def wait_until_online(ip: str, timeout_sec: int = 120) -> bool:
    """Төхөөрөмж асаж сүлжээнд гарч ирэхийг хүлээх (TCP 80 порт)."""
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            with socket.create_connection((ip, 80), timeout=3):
                return True
        except OSError:
            time.sleep(3)
    return False


if __name__ == "__main__":
    import sys

    print(f"Wake-on-LAN илгээж байна -> {MAC_ADDRESS}")
    try:
        send_wol(MAC_ADDRESS, BROADCAST_IP, WOL_PORTS)
    except Exception as exc:
        print(f"АЛДАА: {exc}")
        sys.exit(1)

    print("Төхөөрөмж асаж сүлжээнд гарч ирэхийг хүлээж байна (хамгийн ихдээ 120с)...")
    if wait_until_online("192.168.12.17"):
        print("✅ Төхөөрөмж асаж, сүлжээнд гарч ирлээ (порт 80 нээгдсэн).")
    else:
        print("⚠️ Төхөөрөмж 120с дотор хариу өгсөнгүй.")
        print("   WoL дэмжихгүй эсвэл BIOS/тохиргоонд идэвхжүүлэх шаардлагатай байж магадгүй.")
        sys.exit(1)
