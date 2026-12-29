#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build call/jump xrefs for Thumb+ARM code in an image region."""
import sys
sys.path.insert(0, 'scripts')
from disarm import Disasm
from capstone import *
from collections import defaultdict

def build_xrefs(d, start, end):
    """Returns (callers, jumptargets): dict target -> [(src, kind)]"""
    callers = defaultdict(list)
    jumps = defaultdict(list)
    # Thumb pass
    a = start
    data = d.data
    while a + 2 <= end:
        hw = int.from_bytes(d.read(a, 2) or b'\0\0', 'little')
        hw2 = int.from_bytes(d.read(a+2, 2) or b'\0\0', 'little')
        # BL 16/32: F000-F7FF then F800-FFFF
        if (hw & 0xF800) == 0xF000 and (hw2 & 0xF800) == 0xF800:
            off_hi = hw & 0x7FF
            off_lo = hw2 & 0x7FF
            off = (off_hi << 12) + (off_lo << 1)
            if off & 0x400000: off -= 0x800000
            tgt = a + 4 + off
            callers[tgt].append((a, 'bl'))
            a += 4
            continue
        # BLX imm: F000-F7FF then E800-EFFF
        if (hw & 0xF800) == 0xF000 and (hw2 & 0xF800) == 0xE800:
            off_hi = hw & 0x7FF
            off_lo = hw2 & 0x7FF
            off = (off_hi << 12) + (off_lo << 1)
            if off & 0x400000: off -= 0x800000
            tgt = (a + 4 + off) & ~1
            callers[tgt].append((a, 'blx'))
            a += 4
            continue
        a += 2
    # ARM pass (BL/BLX imm)
    a = start & ~3
    while a + 4 <= end:
        v = d.u32(a)
        if v is None: break
        if (v & 0x0F000000) == 0x0B000000:  # BL
            off = v & 0x00FFFFFF
            if off & 0x800000: off -= 0x1000000
            tgt = a + 8 + (off << 2)
            callers[tgt].append((a, 'BL'))
        elif (v & 0x0F000000) == 0x0A000000:  # B
            off = v & 0x00FFFFFF
            if off & 0x800000: off -= 0x1000000
            tgt = a + 8 + (off << 2)
            jumps[tgt].append((a, 'B'))
        a += 4
    return callers, jumps

if __name__ == '__main__':
    path = sys.argv[1]
    start, end = int(sys.argv[2], 0), int(sys.argv[3], 0)
    target = sys.argv[4] if len(sys.argv) > 4 else None
    data = open(path, 'rb').read()
    d = Disasm(data, 0)
    callers, jumps = build_xrefs(d, start, end)
    if target:
        t = int(target, 0)
        print(f'callers of 0x{t:X}:')
        for src, kind in callers.get(t, []):
            print(f'  0x{src:06X} ({kind})')
        print(f'jumpers of 0x{t:X}:')
        for src, kind in jumps.get(t, []):
            print(f'  0x{src:06X} ({kind})')
    else:
        # print functions with most callers
        for t, refs in sorted(callers.items(), key=lambda kv: -len(kv[1]))[:40]:
            print(f'0x{t:06X}: {len(refs)} callers: ' + ', '.join(f'0x{s:06X}' for s, k in refs[:8]))
