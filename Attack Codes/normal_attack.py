!/usr/bin/env python3
"""
Send 500 ordinary IPv6 ICMP Echo Requests to the lab target.

This is a low-rate connectivity test, not a DoS/DDoS tool.
It sends one request every 0.2 seconds (5 requests/second).

Run:
    sudo python3 send_500_normal_ipv6.py
"""

from scapy.all import IPv6, ICMPv6EchoRequest, send

TARGET = "fd42:100:1::100"
INTERFACE = "eth0"
PACKET_COUNT = 500
INTERVAL_SECONDS = 0.2  # 5 packets per second


def main():
    packet = (
        IPv6(dst=TARGET)
        / ICMPv6EchoRequest(id=0x500, seq=1)
    )

    print(f"Sending {PACKET_COUNT} normal ICMPv6 Echo Requests")
    print(f"Destination: {TARGET}")
    print(f"Interface: {INTERFACE}")
    print(f"Rate: {1 / INTERVAL_SECONDS:.1f} requests/second")
    input("Start Wireshark on the target VM, then press Enter... ")

    # Scapy increments packet sequence fields only if explicitly built;
    # send individually so each request has a distinct sequence number.
    for seq in range(1, PACKET_COUNT + 1):
        request = (
            IPv6(dst=TARGET)
            / ICMPv6EchoRequest(id=0x500, seq=seq)
        )
        send(request, iface=INTERFACE, verbose=False)

        if seq % 50 == 0:
            print(f"Sent {seq}/{PACKET_COUNT}")

        if seq < PACKET_COUNT:
            import time
            time.sleep(INTERVAL_SECONDS)

    print(f"Finished: sent {PACKET_COUNT} Echo Requests.")
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user.")


