#!/usr/bin/env python3
"""
Bounded IPv6 connectivity/load-observation test for an isolated lab.

This is a single-source ICMPv6 test, NOT a DDoS tool.
Limits: maximum 300 Echo Requests, maximum 5 requests/second,
one request at a time, and no spoofed source addresses.

Run on the authorized attacker VM:
    sudo python3 ipv6_bounded_test.py
"""

import time
from scapy.all import IPv6, ICMPv6EchoRequest, sr1, conf

TARGET = "fd42:100:1::100"       # lab victim IPv6 address
INTERFACE = "eth0"
REQUEST_COUNT = 100             # hard cap: 300
INTERVAL_SECONDS = 0.2          # maximum 5 requests/second
REPLY_TIMEOUT_SECONDS = 1.0
HARD_MAX_REQUESTS = 300


def main():
    if not 1 <= REQUEST_COUNT <= HARD_MAX_REQUESTS:
        raise SystemExit(f"REQUEST_COUNT must be between 1 and {HARD_MAX_REQUESTS}.")
    if INTERVAL_SECONDS < 0.2:
     raise SystemExit("Rate limit: interval cannot be less than 0.2 seconds.")

    conf.iface = INTERFACE
    received = 0
    rtts_ms = []

    print(f"Target: {TARGET}")
    print(f"Interface: {INTERFACE}")
    print(f"Requests: {REQUEST_COUNT}; maximum rate: 5 requests/second")
    print("This is a bounded single-source connectivity test, not DDoS.")
    input("Start Wireshark on the target, then press Enter to begin (Ctrl+C to cancel).>

    start = time.monotonic()
    for seq in range(1, REQUEST_COUNT + 1):
        sent_at = time.monotonic()
        request = IPv6(dst=TARGET) / ICMPv6EchoRequest(id=0x4242, seq=seq)
        reply = sr1(request, iface=INTERFACE,
                    timeout=REPLY_TIMEOUT_SECONDS, verbose=False)

        if reply is not None:
            received += 1
            rtt = (time.monotonic() - sent_at) * 1000
            rtts_ms.append(rtt)
            print(f"{seq:03d}: reply received, RTT {rtt:.2f} ms")
        else:
print(f"{seq:03d}: no reply (timeout)")

        remaining = INTERVAL_SECONDS - (time.monotonic() - sent_at)
        if remaining > 0 and seq < REQUEST_COUNT:
            time.sleep(remaining)

    elapsed = time.monotonic() - start
    lost = REQUEST_COUNT - received
    print("\\n--- Results ---")
    print(f"Requests sent: {REQUEST_COUNT}")
    print(f"Replies received: {received}")
    print(f"No replies: {lost}")
    print(f"Observed reply loss: {lost / REQUEST_COUNT * 100:.1f}%")
    print(f"Elapsed time: {elapsed:.2f} seconds")
    if rtts_ms:
        print(f"Average RTT: {sum(rtts_ms) / len(rtts_ms):.2f} ms")
        print(f"Minimum RTT: {min(rtts_ms):.2f} ms")
        print(f"Maximum RTT: {max(rtts_ms):.2f} ms")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\nStopped by user.")