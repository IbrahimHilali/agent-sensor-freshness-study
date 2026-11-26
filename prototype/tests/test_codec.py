import unittest
from msp.codec import Frame, ProtocolError, encode, decode, HEADER, MAX_PAYLOAD

class CodecTests(unittest.TestCase):
    def test_roundtrip(self):
        f = Frame(12, 123, 456789, 7, b"\\x00\\xffsensor")
        self.assertEqual(decode(encode(f)), f)

    def test_empty(self):
        f = Frame(0, 0, 0, 0, b"")
        self.assertEqual(decode(encode(f)), f)

    def test_short_header(self):
        with self.assertRaises(ProtocolError):
            decode(b"MSP1")

    def test_trailing_bytes(self):
        with self.assertRaises(ProtocolError):
            decode(encode(Frame(1, 2, 3, 4, b"a")) + b"z")

    def test_payload_limit(self):
        with self.assertRaises(ProtocolError):
            encode(Frame(1, 2, 3, 4, b"x" * (MAX_PAYLOAD + 1)))

    def test_corrupt_magic(self):
        b = bytearray(encode(Frame(1, 2, 3, 4, b"x")))
        b[0] = 0
        with self.assertRaises(ProtocolError):
            decode(bytes(b))

    def test_bad_version(self):
        b = bytearray(encode(Frame(1, 2, 3, 4, b"x")))
        b[4] = 99
        with self.assertRaises(ProtocolError):
            decode(bytes(b))

    def test_bad_length(self):
        b = bytearray(encode(Frame(1, 2, 3, 4, b"x")))
        b[6:8] = (41).to_bytes(2, "big")
        with self.assertRaises(ProtocolError):
            decode(bytes(b))

    def test_bad_integer(self):
        with self.assertRaises(ProtocolError):
            encode(Frame(-1, 2, 3, 4, b"x"))

if __name__ == "__main__":
    unittest.main()
