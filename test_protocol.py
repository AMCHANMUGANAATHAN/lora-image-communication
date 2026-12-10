import unittest
from protocol import Packet, packetize, route_sft, route_ift, aggregate, md5_hex

class ProtocolTests(unittest.TestCase):
    def test_packet_encode_decode(self):
        p = Packet(12, b"hello")
        self.assertEqual(Packet.decode(p.encode()), p)

    def test_sft_reconstruction(self):
        data = bytes(range(256)) * 3
        packets = packetize(data, 227)
        master, slave = route_sft(packets)
        self.assertEqual(slave, [])
        self.assertEqual(aggregate(master), data)

    def test_ift_alternating_distribution_and_reconstruction(self):
        data = b"image-payload-" * 100
        packets = packetize(data, 227)
        master, slave = route_ift(packets)
        self.assertTrue(all(p.sequence % 2 == 0 for p in master))
        self.assertTrue(all(p.sequence % 2 == 1 for p in slave))
        self.assertEqual(aggregate(master, slave), data)

    def test_missing_packet_is_detected(self):
        packets = packetize(b"abcdefghij", 3)
        with self.assertRaisesRegex(ValueError, "missing packet"):
            aggregate([packets[0], packets[2]])

    def test_md5(self):
        self.assertEqual(md5_hex(b"abc"), "900150983cd24fb0d6963f7d28e17f72")

if __name__ == "__main__":
    unittest.main()
