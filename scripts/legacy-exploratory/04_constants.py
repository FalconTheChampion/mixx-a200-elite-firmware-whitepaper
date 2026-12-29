#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract TRUE literal-pool constants (referenced by LDR [pc,#imm]) from ARM code."""
import sys
sys.path.insert(0, 'scripts')
from disarm import Disasm
from collections import Counter, defaultdict

DUMP = '/tmp/fw_extract/mixx-a200-elite-firmware-archive-main/dumps/flash-4MiB.bin'

def literal_refs(d, start, end):
    """Return dict lit_addr -> (value, [ref_pcs]). Union of ARM + Thumb decodes."""
    refs = {}
    def add(lit, pc):
        v = d.u32(lit)
        if v is None: return
        ent = refs.get(lit)
        if ent is None:
            refs[lit] = (v, [pc])
        else:
            ent[1].append(pc)
    # ARM pass
    for addr, size, mnem, ops, raw in d.disasm_range(start, end, thumb=False):
        if mnem == 'ldr' and '[pc' in ops and ('#' in ops):
            try:
                imm_s = ops.split('#')[-1].rstrip(']').strip()
                neg = imm_s.startswith('-')
                imm = int(imm_s.lstrip('+-'), 0) * (-1 if neg else 1)
            except ValueError:
                continue
            add(addr + 8 + imm, addr)
    # Thumb pass: 16-bit ldr rD,[pc,#imm8*4] = 0x48xx..0x4Fxx
    a = start
    while a + 2 <= end:
        hw = int.from_bytes(d.read(a, 2) or b'\0\0', 'little')
        if (hw & 0xF800) == 0x4800:
            imm = (hw & 0xFF) * 4
            lit = ((a + 4) & ~3) + imm
            add(lit, a)
        a += 2
    # Thumb-2 32-bit LDR.W rT,[pc,#imm12] (F85D xT ...) — approximate: pattern F8 DF
    a = start
    while a + 4 <= end:
        hw = int.from_bytes(d.read(a, 2) or b'\0\0', 'little')
        if hw == 0xF8DF:
            lo = int.from_bytes(d.read(a+2, 2) or b'\0\0', 'little')
            rt = (lo >> 12) & 0xF
            imm12 = lo & 0xFFF
            add(((a + 4) & ~3) + imm12, a)
        a += 2
    return refs

def main(start, end, label):
    data = open(DUMP, 'rb').read()
    d = Disasm(data, 0)
    refs = literal_refs(d, start, end)
    mmio = defaultdict(list)   # value -> [pcs]
    ram = defaultdict(list)
    img = defaultdict(list)
    other = defaultdict(list)
    for lit, (v, pcs) in refs.items():
        if 0x80000000 <= v <= 0x8FFFFFFF:
            mmio[v] += pcs
        elif 0x00400000 <= v < 0x00500000 or 0x04000000 <= v < 0x05000000 or 0x01000000 <= v < 0x02000000:
            ram[v] += pcs
        elif 0x300 <= v < 0x400000:
            img[v] += pcs
        else:
            other[v] += pcs
    print(f'=== {label}: {len(refs)} literal slots ===')
    print(f'-- MMIO ({len(mmio)} unique) --')
    for v, pcs in sorted(mmio.items()):
        print(f'  0x{v:08X}  refs@{", ".join(f"0x{p:06X}" for p in pcs[:6])}')
    print(f'-- RAM ({len(ram)} unique) --')
    for v, pcs in sorted(ram.items()):
        print(f'  0x{v:08X}  refs@{", ".join(f"0x{p:06X}" for p in pcs[:6])}')
    print(f'-- in-image/flash offsets ({len(img)} unique, top 30) --')
    for v, pcs in sorted(img.items(), key=lambda kv: -len(kv[1]))[:30]:
        print(f'  0x{v:08X} x{len(pcs)}')
    return mmio, ram

if __name__ == '__main__':
    main(int(sys.argv[1], 0), int(sys.argv[2], 0), sys.argv[3] if len(sys.argv) > 3 else 'region')
