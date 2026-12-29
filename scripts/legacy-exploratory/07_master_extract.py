#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Master extraction: strings, MMIO/ADI register references from all firmware images.
Produces CSVs into the output directory. Base addresses: ps=0x00000000 (XIP),
kern/user/rsrc = image-relative offsets (load bases documented separately)."""
import sys, os, re, struct, csv
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

DUMP = '/tmp/fw_extract/mixx-a200-elite-firmware-archive-main/dumps/flash-4MiB.bin'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/analysis_out'

def load_images():
    flash = open(DUMP, 'rb').read()
    imgs = {
        'ps (FDL1 boot block)': (flash[:0x42970], 0x00000000),
        'kern (IMAG/OS)': (open('/tmp/kern.bin', 'rb').read(), None),
        'user (APP/MMI)': (open('/tmp/user.bin', 'rb').read(), None),
        'rsrc (resources)': (open('/tmp/rsrc.bin', 'rb').read(), None),
    }
    return imgs

def thumb_literal_refs(data, start, end):
    """Yield (pc, lit_off, value) for Thumb 16-bit LDR-literal and 32-bit LDR.W."""
    out = []
    a = start
    while a + 2 <= end:
        hw = int.from_bytes(data[a:a+2], 'little')
        if (hw & 0xF800) == 0x4800:
            lit = ((a + 4) & ~3) + (hw & 0xFF) * 4
            if lit + 4 <= len(data):
                out.append((a, lit, int.from_bytes(data[lit:lit+4], 'little')))
        if hw == 0xF8DF and a + 4 <= end:
            lo = int.from_bytes(data[a+2:a+4], 'little')
            lit = ((a + 4) & ~3) + (lo & 0xFFF)
            if lit + 4 <= len(data):
                out.append((a, lit, int.from_bytes(data[lit:lit+4], 'little')))
            a += 4
            continue
        a += 2
    return out

def arm_literal_refs(data, start, end):
    out = []
    for a in range(start & ~3, end, 4):
        v = int.from_bytes(data[a:a+4], 'little')
        # LDR rX, [PC, #imm] : cond 01 01 U 00 1 1111 rd imm12
        if (v & 0x0F7F0000) == 0x051F0000:
            rd = (v >> 12) & 0xF
            if rd != 15:
                imm = v & 0xFFF
                if v & 0x00800000:  # U bit: add
                    lit = a + 8 + imm
                else:
                    lit = a + 8 - imm
                if 0 <= lit <= len(data) - 4:
                    out.append((a, lit, int.from_bytes(data[lit:lit+4], 'little')))
    return out

# Register bank classification from reverse engineering
BANKS = [
    (0x00000000, 0x00400000, 'NOR flash (XIP window, aliased/mirrored)'),
    (0x00400000, 0x00440000, 'IRAM (internal SRAM 256 KiB, remapped to 0x0 after boot)'),
    (0x01000000, 0x01001000, 'Boot SRAM (BootROM handoff flags)'),
    (0x04000000, 0x04400000, 'PSRAM / external SRAM (4 MiB, 32 Mbit)'),
    (0x08000000, 0x08500000, 'DSP/shared memory window 1 (5 MiB @ 0x043CB000)'),
    (0x08500000, 0x08900000, 'DSP/shared memory window 2 (4 MiB @ 0x40002000)'),
    (0x20500000, 0x20501000, 'AHB / IRQ controller (INTC) + chip ID'),
    (0x40000000, 0x40003000, 'DSP mailbox / shared control'),
    (0x80000000, 0x80100000, 'APB peripheral bank 0'),
    (0x81000000, 0x81100000, 'SYST system counter/timer'),
    (0x81020000, 0x81030000, 'UART0-2'),
    (0x82000000, 0x82001000, 'SADC sigma-delta ADC'),
    (0x82000800, 0x82001000, 'peripheral (GR/TMR/PIN?)'),
    (0x82001000, 0x82002000, 'GPIO / PIN config bank'),
    (0x82002000, 0x82003000, 'Timer/PWM/Keypad bank'),
    (0x82001600, 0x82001700, 'LZMA hardware decompressor engine'),
    (0x82003000, 0x82004000, 'GPIO port banks (A/D)'),
    (0x83000000, 0x83100000, 'Watchdog timer (WDG)'),
    (0x88002000, 0x88003000, 'SFC serial flash controller (NOR)'),
    (0x8A001000, 0x8A002000, 'EIC external interrupt controller'),
    (0x8B000000, 0x8B010000, 'ADI analog-die interface window (PMIC regs)'),
    (0x8C000000, 0x8C010000, 'USB device controller'),
]

def classify(addr):
    for lo, hi, name in BANKS:
        if lo <= addr < hi:
            return name
    if 0x80000000 <= addr <= 0x8FFFFFFF:
        return 'unknown 0x8xxxxxxx peripheral'
    if 0x04000000 <= addr < 0x05000000:
        return 'PSRAM data/bss pointer'
    if 0x00400000 <= addr < 0x00500000:
        return 'IRAM pointer'
    return ''

STR_RE = re.compile(rb'[\x20-\x7e]{6,}')

def main():
    os.makedirs(OUT, exist_ok=True)
    imgs = load_images()

    # 1. strings CSVs
    for name, (data, base) in imgs.items():
        fn = name.split(' ')[0]
        with open(f'{OUT}/strings_{fn}.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['offset_in_image', 'image', 'string'])
            for m in STR_RE.finditer(data):
                w.writerow([f'0x{m.start():06X}', name, m.group().decode('ascii')])

    # 2. MMIO register references
    regrows = {}
    for name, (data, base) in imgs.items():
        fn = name.split(' ')[0]
        n = len(data)
        refs = thumb_literal_refs(data, 0, n) + arm_literal_refs(data, 0, n)
        seen = set()
        for pc, lit, val in refs:
            if (pc, lit, val) in seen: continue
            seen.add((pc, lit, val))
            if 0x80000000 <= val <= 0x8FFFFFFF or 0x20500000 <= val < 0x20600000 or \
               0x40000000 <= val < 0x40010000 or 0x8B000000 <= val < 0x8B010000:
                key = (val, fn)
                if key not in regrows:
                    regrows[key] = []
                regrows[key].append(pc)
    with open(f'{OUT}/mmio_registers.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['address', 'bank_classification', 'image', 'reference_count', 'code_refs_offsets'])
        for (val, fn), pcs in sorted(regrows.items()):
            w.writerow([f'0x{val:08X}', classify(val), fn, len(pcs),
                        ' '.join(f'0x{p:06X}' for p in sorted(pcs)[:12])])

    # 3. ADI window deep-dive (0x8B000000..0x8B00FFFF)
    with open(f'{OUT}/adi_registers.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['address', 'adi_reg_index', 'image', 'reference_count', 'code_refs_offsets'])
        for (val, fn), pcs in sorted(regrows.items()):
            if 0x8B000000 <= val < 0x8B010000:
                w.writerow([f'0x{val:08X}', (val - 0x8B000000) >> 2, fn, len(pcs),
                            ' '.join(f'0x{p:06X}' for p in sorted(pcs)[:12])])

    print('extraction complete ->', OUT)
    # summary
    mmio_total = len(regrows)
    adi = [k for k in regrows if 0x8B000000 <= k[0] < 0x8B010000]
    print(f'unique MMIO refs: {mmio_total}, ADI window regs: {len(adi)}')
    for name, (data, base) in imgs.items():
        print(f'{name}: {len(data)} bytes')

if __name__ == '__main__':
    main()
