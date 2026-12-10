"""Run a local SFT/IFT packet-flow demonstration using a sample byte string."""
from protocol import packetize, route_sft, route_ift, aggregate, md5_hex

def main():
    original = (b"LoRa image communication reference demo. " * 80)
    packets = packetize(original, payload_size=227)

    sft_master, sft_slave = route_sft(packets)
    sft_rebuilt = aggregate(sft_master, sft_slave)

    ift_master, ift_slave = route_ift(packets)
    # In the real three-node arrangement, the Slave forwards its packets to Master.
    ift_rebuilt = aggregate(ift_master, ift_slave)

    print(f"Input bytes       : {len(original)}")
    print(f"Packet count      : {len(packets)}")
    print(f"SFT Master packets: {len(sft_master)}")
    print(f"IFT Master packets: {len(ift_master)}")
    print(f"IFT Slave packets : {len(ift_slave)}")
    print(f"SFT MD5           : {md5_hex(sft_rebuilt)}")
    print(f"IFT MD5           : {md5_hex(ift_rebuilt)}")
    print(f"Original MD5      : {md5_hex(original)}")
    print(f"SFT integrity     : {'PASS' if sft_rebuilt == original else 'FAIL'}")
    print(f"IFT integrity     : {'PASS' if ift_rebuilt == original else 'FAIL'}")

if __name__ == "__main__":
    main()
