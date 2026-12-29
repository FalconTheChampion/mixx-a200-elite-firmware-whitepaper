# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import struct
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "analyze_raw_flash.py"
SPEC = importlib.util.spec_from_file_location("analyze_raw_flash", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def capn_fixture(*, sentinel=0):
    # One synthetic CAPN chunk at relative 0x10; table starts at relative 0x30.
    raw = bytearray(0x40)
    struct.pack_into("<4I", raw, 0, 0x4E504143, 0, 0x30, 1)
    raw[0x10] = 0x5A
    struct.pack_into("<I", raw, 0x11, 0x01000000)
    struct.pack_into("<Q", raw, 0x15, 4)
    raw[0x1D] = sentinel
    raw[0x1E:0x22] = bytes.fromhex("01020304")
    struct.pack_into("<I", raw, 0x30, 0x10)
    return bytes(raw)


class CapnParserTests(unittest.TestCase):
    def test_parses_single_chunk_header(self):
        rows = MODULE.capn_rows(capn_fixture(), "test", 0, 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["flash_offset"], "0x000010")
        self.assertEqual(rows[0]["compressed_stream_offset"], "0x000022")
        self.assertEqual(rows[0]["chunk_total_size"], 32)
        self.assertEqual(rows[0]["uncompressed_size"], 4)

    def test_rejects_nonzero_header_sentinel(self):
        with self.assertRaises(ValueError):
            MODULE.capn_rows(capn_fixture(sentinel=1), "test", 0, 1)

    def test_rejects_bad_capn_magic(self):
        raw = bytearray(capn_fixture())
        raw[0:4] = b"NOPE"
        with self.assertRaises(ValueError):
            MODULE.capn_rows(bytes(raw), "test", 0, 1)


if __name__ == "__main__":
    unittest.main()
