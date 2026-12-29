# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "reproduce_from_raw.py"
SPEC = importlib.util.spec_from_file_location("reproduce_from_raw", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class Lzdec3Tests(unittest.TestCase):
    def test_literals_followed_by_zero_run(self):
        # Four-byte token: three literal bytes, then a three-byte zero run.
        encoded = bytes([0x04, 0x00]) + b"ABC" + bytes([0x31])
        self.assertEqual(MODULE.decode_lzdec3(encoded, 6), b"ABC\0\0\0")

    def test_short_back_reference(self):
        # Emit ABC, then repeat the previous byte three times (distance = 1).
        encoded = bytes([0x04, 0x00]) + b"ABC" + bytes([0x19, 0x01])
        self.assertEqual(MODULE.decode_lzdec3(encoded, 6), b"ABCCCC")

    def test_rejects_truncated_stream(self):
        with self.assertRaises(ValueError):
            MODULE.decode_lzdec3(b"", 1)

    def test_rejects_invalid_back_reference(self):
        with self.assertRaises(ValueError):
            MODULE.decode_lzdec3(bytes([0x19, 0x01]), 3)


if __name__ == "__main__":
    unittest.main()
