#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Flash region mapper: classify 4 KiB blocks by entropy/content, find LZMA candidates."""
import sys, math, collections

def entropy(b):
    if not b: return 0.0
    c = collections.Counter(b)
    n = len(b)
    return -sum((v/n) * math.log2(v/n) for v in c.values())

def main(path, out):
    data = open(path, 'rb').read()
    BLK = 4096
    rows = []
    for off in range(0, len(data), BLK):
        blk = data[off:off+BLK]
        e = entropy(blk)
        ff = blk.count(0xFF) / len(blk)
        zero = blk.count(0x00) / len(blk)
        # ascii-printable ratio
        pr = sum(1 for b in blk if 32 <= b < 127 or b in (9, 10, 13)) / len(blk)
        if ff > 0.98: cls = 'ERASED'
        elif zero > 0.95: cls = 'ZERO'
        elif e > 7.2: cls = 'HIGH-ENTROPY'
        elif pr > 0.85: cls = 'TEXT'
        else: cls = 'CODE/DATA'
        rows.append((off, e, ff, zero, pr, cls))
    # merge contiguous same-class blocks
    merged = []
    for r in rows:
        if merged and merged[-1][5] == r[5]:
            merged[-1] = (merged[-1][0], None, None, None, None, merged[-1][5], merged[-1][6] + 1)
            merged[-1] = (merged[-1][0], r[1], r[2], r[3], r[4], r[5], merged[-1][6])
        else:
            merged.append((r[0], r[1], r[2], r[3], r[4], r[5], 1))
    with open(out, 'w') as f:
        f.write("start_offset,end_offset,size_bytes,block_count,class,avg_entropy_start\n")
        for m in merged:
            f.write(f"0x{m[0]:06X},0x{m[0]+m[6]*4096:06X},{m[6]*4096},{m[6]},{m[5]},{m[1]:.3f}\n")
    # summary
    print(f"total size: {len(data)} bytes, {len(data)//4096} blocks")
    cnt = collections.Counter(r[5] for r in rows)
    for k, v in cnt.most_common():
        print(f"  {k:14s} {v*4096//1024:6d} KiB ({v} blocks)")
    # LZMA header candidates: 5D 00 00 xx 00 (props=0x5D, dictsize word, common 0x10/0x80/0x00)
    print("\nLZMA header candidates (5D 00 00 .. 00):")
    i = 0
    n = 0
    while True:
        i = data.find(b'\x5d\x00\x00', i)
        if i < 0: break
        if i + 13 <= len(data):
            ds = int.from_bytes(data[i+1:i+5], 'little')
            usize = int.from_bytes(data[i+5:i+13], 'little')
            plausible = 0 < ds <= 0x1000000 and 0 < usize < 0x1000000
            if plausible:
                print(f"  0x{i:06X}: dict=0x{ds:X} usize={usize} (0x{usize:X})")
                n += 1
        i += 1
        if n > 200: print("  ... (truncated)"); break

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
