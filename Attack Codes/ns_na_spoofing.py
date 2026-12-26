from scapy.all import *

def spoof_icmp(src_ip, dst_ip, count=100):
    # Create an ICMP echo request packet
    packet = IPv6(src=src_ip, dst=dst_ip)/ICMPv6EchoRequest()
    
    # Send the packet
    send(packet, count=count, verbose=0)
    
    print(f"Sent {count} ICMP echo requests from {src_ip} to {dst_ip}")

# Set the source IP to the spoofed IP
src_ip = "fd42:100:1::25"
# Set the destination IP to the target VM's IP
dst_ip = "fd42:100:1::100"

# Call the function with a count of 100 packets
spoof_icmp(src_ip, dst_ip)


