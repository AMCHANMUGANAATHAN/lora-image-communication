"""Educational packet framing and SFT/IFT packet-routing reference.

This is a recreated software reference model, not the original internship source.
It models packetization, alternating receiver assignment, forwarding, and reassembly.
It does not access SX1262 hardware or the Waveshare radio library.
"""
from dataclasses import dataclass
import hashlib
import struct
from typing import Iterable

MAGIC = b"SFT"
EOF_MARKER = b"EOF"
HEADER = struct.Struct("!3sHH")  # magic, sequence number, payload length
DEFAULT_PAYLOAD_SIZE = 227


@dataclass(frozen=True)
class Packet:
    sequence: int
    payload: bytes

    def encode(self) -> bytes:
        if not 0 <= self.sequence <= 0xFFFF:
            raise ValueError("sequence number must fit in 16 bits")
        if len(self.payload) > 0xFFFF:
            raise ValueError("payload too large for 16-bit length field")
        return HEADER.pack(MAGIC, self.sequence, len(self.payload)) + self.payload

    @classmethod
    def decode(cls, raw: bytes) -> "Packet":
        if len(raw) < HEADER.size:
            raise ValueError("packet shorter than header")
        magic, sequence, length = HEADER.unpack(raw[:HEADER.size])
        if magic != MAGIC:
            raise ValueError("invalid packet header")
        payload = raw[HEADER.size:]
        if len(payload) != length:
            raise ValueError("payload length does not match header")
        return cls(sequence, payload)


def packetize(data: bytes, payload_size: int = DEFAULT_PAYLOAD_SIZE) -> list[Packet]:
    if payload_size <= 0:
        raise ValueError("payload_size must be positive")
    return [
        Packet(i, data[offset:offset + payload_size])
        for i, offset in enumerate(range(0, len(data), payload_size))
    ]


def route_sft(packets: Iterable[Packet]) -> tuple[list[Packet], list[Packet]]:
    """SFT: all packets arrive through the Master path; Slave path remains empty."""
    return list(packets), []


def route_ift(packets: Iterable[Packet]) -> tuple[list[Packet], list[Packet]]:
    """IFT: even sequence numbers go to Master; odd sequence numbers go to Slave."""
    master, slave = [], []
    for packet in packets:
        (master if packet.sequence % 2 == 0 else slave).append(packet)
    return master, slave


def aggregate(master_packets: Iterable[Packet],
              slave_packets: Iterable[Packet] = ()) -> bytes:
    """Model Slave-to-Master forwarding, sequence ordering, and reconstruction."""
    received = {}
    for packet in list(master_packets) + list(slave_packets):
        if packet.sequence in received:
            raise ValueError(f"duplicate packet sequence: {packet.sequence}")
        received[packet.sequence] = packet.payload
    if not received:
        return b""
    expected = set(range(max(received) + 1))
    missing = sorted(expected - set(received))
    if missing:
        raise ValueError(f"missing packet sequence(s): {missing}")
    return b"".join(received[i] for i in range(len(received)))


def md5_hex(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()
