#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""ARM (little-endian) disassembler & analyzer for SPD SC6531 firmware images.
Usage as library: from disarm import Disasm
"""
import sys
from capstone import *
from capstone.arm import *

class Disasm:
    def __init__(self, data, base):
        self.data = data
        self.base = base
        self.md = Cs(CS_ARCH_ARM, CS_MODE_LITTLE_ENDIAN | CS_MODE_ARM)
        self.md.detail = True
        self.mdt = Cs(CS_ARCH_ARM, CS_MODE_LITTLE_ENDIAN | CS_MODE_THUMB)
        self.mdt.detail = True

    def read(self, addr, n):
        o = addr - self.base
        if 0 <= o <= len(self.data) - n:
            return self.data[o:o+n]
        return None

    def u32(self, addr):
        b = self.read(addr, 4)
        return int.from_bytes(b, 'little') if b else None

    def disasm_range(self, start, end, thumb=False, resolve_pool=True):
        """Disassemble [start,end) linearly, skipping undecodable words; returns list of tuples."""
        md = self.mdt if thumb else self.md
        out = []
        addr = start
        while addr < end:
            code = self.read(addr, min(4, end - addr))
            if not code:
                break
            got = False
            for ins in md.disasm(code, addr):
                out.append((ins.address, ins.size, ins.mnemonic, ins.op_str, ins.bytes.hex()))
                addr += ins.size
                got = True
            if not got:
                raw = self.read(addr, 4)
                out.append((addr, 4, '.word', f'0x{int.from_bytes(raw, "little"):08x}', raw.hex()))
                addr += 4
        return out

    def find_functions(self, start, end):
        """Heuristic: find function entry points (push {..., lr}) in ARM code."""
        funcs = []
        addr = start
        while addr < end:
            v = self.u32(addr)
            if v is None: break
            # PUSH with LR: e92dxxxx with bit 14 (LR) set, common prologue; also STMDB sp!
            if (v & 0x0FFF0000) == 0x092D0000 and (v & 0x4000):  # PUSH {... lr}
                funcs.append(addr)
            addr += 4
        return funcs

    def disasm_annotated(self, start, end, thumb=False):
        """Disassemble with literal-pool values annotated: ldr rX,[pc,#i] ; =0xVAL"""
        out = []
        for addr, size, mnem, ops, raw in self.disasm_range(start, end, thumb=thumb):
            ann = ''
            if mnem in ('ldr', 'ldrw') and '[pc' in ops:
                try:
                    imm_s = ops.split('#')[-1].rstrip(']').strip()
                    neg = imm_s.startswith('-')
                    imm = int(imm_s.lstrip('+-'), 0) * (-1 if neg else 1)
                except ValueError:
                    imm = None
                if imm is not None:
                    if thumb:
                        lit = ((addr + 4) & ~3) + imm
                    else:
                        lit = addr + 8 + imm
                    v = self.u32(lit)
                    if v is not None:
                        tgt = ''
                        off = v - self.base
                        if 0 <= off < len(self.data):
                            tgt = f' -> off 0x{off:06X}'
                        ann = f'   ; =0x{v:08X}{tgt}'
            out.append((addr, size, mnem, ops, raw, ann))
        return out

    def print_annotated(self, start, end, thumb=False):
        for addr, size, mnem, ops, raw, ann in self.disasm_annotated(start, end, thumb):
            print(f'{addr:08x}: {raw:<10s} {mnem:<8s} {ops}{ann}')

    def extract_constants(self, start, end, value_filter=None):
        """Extract literal-pool constants referenced by LDR rX,[pc,#imm] in [start,end).
        Returns list of (pc, target_addr, constant_value)."""
        res = []
        ins_list = self.disasm_range(start, end)
        for addr, size, mnem, ops, raw in ins_list:
            if mnem == 'ldr' and '[pc' in ops:
                # compute literal addr
                try:
                    imm = int(ops.split('#')[-1].rstrip(']'), 0)
                except ValueError:
                    continue
                lit_addr = (addr + 8 + imm) & ~3 if False else addr + 8 + imm
                # capstone prints ldr r0, [pc, #0x123]
                v = self.u32(lit_addr)
                if v is None: continue
                if value_filter is None or value_filter(v):
                    res.append((addr, lit_addr, v))
        return res

def fmt_asm(lst, resolve=None):
    lines = []
    for addr, size, mnem, ops, raw in lst:
        extra = ''
        if resolve:
            r = resolve(addr)
            if r: extra = f'   ; {r}'
        lines.append(f'{addr:08x}: {raw:<10s} {mnem:<8s} {ops}{extra}')
    return '\n'.join(lines)

if __name__ == '__main__':
    path, start, end = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0)
    base = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0
    data = open(path, 'rb').read()
    d = Disasm(data, base)
    print(fmt_asm(d.disasm_range(start, end)))
