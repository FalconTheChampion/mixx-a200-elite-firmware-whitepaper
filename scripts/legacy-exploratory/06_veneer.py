#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve Thumb veneer chains (push {ip,lr}; b X  /  b X) to final targets."""
import sys
sys.path.insert(0, 'scripts')
from disarm import Disasm
from collections import defaultdict

def resolve(d, addr, depth=0, seen=None):
    """Follow veneers: 'push {ip,lr}' or 'push.w {ip,lr}' followed by 'b'."""
    if seen is None: seen = set()
    if addr in seen or depth > 10: return addr
    seen.add(addr)
    ins = d.disasm_range(addr, addr + 16, thumb=True)
    if not ins: return addr
    a0, sz0, m0, o0, _ = ins[0]
    idx = 1
    # skip push instructions
    while idx < len(ins) and ins[idx-1][2] in ('push', 'push.w') :
        idx += 1
    # hmm, simpler: scan first few instructions for an unconditional branch
    for a, sz, m, o, _ in ins[:4]:
        if m in ('b', 'b.w') and a >= addr:
            try:
                tgt = int(o.replace('#', ''), 0)
                return resolve(d, tgt, depth+1, seen)
            except ValueError:
                return addr
    return addr

def xrefs_with_veneers(d, start, end):
    callers = defaultdict(list)
    a = start
    while a + 2 <= end:
        hw = int.from_bytes(d.read(a, 2) or b'\0\0', 'little')
        hw2 = int.from_bytes(d.read(a+2, 2) or b'\0\0', 'little')
        if (hw & 0xF800) == 0xF000 and (hw2 & 0xF800) in (0xF800, 0xE800):
            off_hi = hw & 0x7FF
            off_lo = hw2 & 0x7FF
            off = (off_hi << 12) + (off_lo << 1)
            if off & 0x400000: off -= 0x800000
            tgt = (a + 4 + off) & ~1
            final = resolve(d, tgt)
            callers[final].append((a, 'bl' if (hw2 & 0xF800) == 0xF800 else 'blx'))
            a += 4
            continue
        a += 2
    return callers

if __name__ == '__main__':
    data = open(sys.argv[1], 'rb').read()
    d = Disasm(data, 0)
    if len(sys.argv) > 2:
        callers = xrefs_with_veneers(d, 0x400, 0x2B800)
        t = int(sys.argv[2], 0)
        print(f'callers of 0x{t:X} (veneer-resolved):')
        for src, kind in callers.get(t, []):
            print(f'  0x{src:06X} ({kind})')
    else:
        callers = xrefs_with_veneers(d, 0x400, 0x2B800)
        for t, refs in sorted(callers.items(), key=lambda kv: -len(kv[1]))[:30]:
            print(f'0x{t:06X}: {len(refs)} callers')
