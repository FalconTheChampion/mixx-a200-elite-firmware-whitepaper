#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Produce all structured CSV datasets for the MIXX A200 Elite firmware analysis."""
import struct, csv, os, re, sys

DUMP = '/tmp/fw_extract/mixx-a200-elite-firmware-archive-main/dumps/flash-4MiB.bin'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/analysis_out'
os.makedirs(OUT, exist_ok=True)
data = open(DUMP, 'rb').read()

def u32(o): return struct.unpack_from('<I', data, o)[0]
def u16(o): return struct.unpack_from('<H', data, o)[0]
def cstr(o, n=8):
    return data[o:o+n].split(b'\0')[0].decode('ascii', 'replace')

# ============ 1. flash_layout.csv ============
regions = [
    (0x000000, 0x042970, 'ps.bin', 'Boot block / FDL1 "Spreadtrum Boot Block v3.0" (XIP ARM code, tables, init data)'),
    (0x042970, 0x04D630, 'ps init data', 'Boot init segments (copy/lzdec3/zero) + padding'),
    (0x04D630, 0x2889DC, 'user BZP', 'DRPS archive: "user" block (CAPN, 856 LZMA-SPRD chunks)'),
    (0x2889DC, 0x381D00, 'rsrc BZP', 'DRPS archive: "rSso" resources block (CAPN, 317 LZMA-SPRD chunks)'),
    (0x323D8C, 0x381D00, 'kern BZP', 'DRPS archive: "IMAG" kernel block (1 block)'),
    (0x381D00, 0x382000, 'end markers', 'Firmware end markers / padding'),
    (0x382000, 0x3A8000, 'erased', 'Erased flash (0xFF)'),
    (0x3A8000, 0x3D0000, 'NV #1', 'Non-volatile data: audio profiles, calibration, APN provisioning'),
    (0x3D0000, 0x3E5000, 'NV #2 (backup)', 'Second NV copy (audio profiles, calibration)'),
    (0x3E5000, 0x3EC000, 'NV #3', 'Third NV copy (product info, APN)'),
    (0x3EC000, 0x3FD000, 'FAT12 filesystem', 'User data partition ("SPRD NO NAME FAT12")'),
    (0x3FD000, 0x400000, 'FAT12 tail / misc', 'Filesystem tail, ENVSET.INI, wallpaper data'),
]
with open(f'{OUT}/flash_layout.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['start', 'end', 'size', 'name', 'description'])
    for s, e, n, d in regions:
        w.writerow([f'0x{s:06X}', f'0x{e:06X}', e - s, n, d])

# ============ 2. stone_image_structure.csv ============
rows = [
    ('TRAPGAMI', 0x3E8, 's_download_file_config header: kern=0x323D8C user=0x4D630'),
    ('HGAM.CFS', 0x468, 'Flash chip select info: CS0 JEDEC 0xC86016 (GigaDevice), 4 MiB'),
    ('init_table', 0x554, 'Boot segment init table (copy / lzdec3 / zero ops)'),
    ('memory_map', 0x2DCC8, 'SoC memory region descriptors'),
    ('pinmap', 0x2FFCC, 'GPIO pin multiplexing table'),
    ('devices_tab', 0x308C4, 'Device/bus tree (chip SC6531): 50 modules'),
    ('DRPS #1', 0x4D630, 'BZP archive: blocks "user" + "rSso"'),
    ('CAPN user', 0x4D640, 'NPAC container: 856 chunks -> user.bin (3,504,272 B)'),
    ('CAPN rSso', 0x2889DC, 'NPAC container: 317 chunks -> rsrc.bin (1,296,724 B)'),
    ('DRPS #2', 0x323D8C, 'BZP archive: block "IMAG" (kernel)'),
    ('keymap', 0x4099DCC - 0, 'NOTE: keymap at RAM 0x4099DCC (from decompressed data)'),
]
with open(f'{OUT}/stone_image_structure.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['structure', 'flash_offset', 'description'])
    for a, b, c in rows:
        w.writerow([a, f'0x{b:06X}' if b < 0x400000 else f'0x{b:08X}', c])

# ============ 3. compression_chunks.csv ============
with open(f'{OUT}/compression_chunks.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['container', 'chunk_index', 'flash_offset', 'props_byte', 'dict_size',
                'unpacked_size_field', 'trailer_bytes', 'compressed_stream_offset', 'chunk_total_size'])
    for capn_off, tbl_off, label in [(0x4D640, 0x4D640 + u32(0x4D640 + 8), 'user'),
                                     (0x2889DC, 0x2889DC + u32(0x2889DC + 8), 'rSso')]:
        n = u32(capn_off + 12)
        # find chunk-header pattern positions
        pat = bytes.fromhex('5a00000001001000')
        offs = []
        i = data.find(pat, capn_off)
        while i >= 0 and len(offs) < n:
            offs.append(i)
            i = data.find(pat, i + 4)
        # table-driven
        for idx in range(n):
            toff = tbl_off + 4 * idx
            if toff + 4 > len(data):
                break
            rel = u32(toff)
            coff = capn_off + rel
            if coff + 16 > len(data):
                continue
            props = data[coff]
            dictsz = u32(coff + 1)
            usize = struct.unpack_from('<Q', data, coff + 5)[0]
            trailer = data[coff + 13:coff + 16].hex()
            nxt_rel = u32(tbl_off + 4 * (idx + 1)) if idx + 1 < n else None
            total = (capn_off + nxt_rel - coff) if nxt_rel else 0
            w.writerow([label, idx, f'0x{coff:06X}', f'0x{props:02X}', f'0x{dictsz:08X}',
                        usize, trailer, f'0x{coff+16:06X}', total])

# ============ 4. memory_map.csv ============
mem = [
    ('0x00000000', '0x00400000', 'NOR flash XIP window (4 MiB), mirrored in 16 MiB address space'),
    ('0x00400000', '0x00440000', 'IRAM internal SRAM 256 KiB (remapped to 0x0 at boot; FDL1 executes here)'),
    ('0x01000000', '0x01001000', 'Boot SRAM 4 KiB (BootROM handoff flags, e.g. 0x10000FE0 boot flag)'),
    ('0x04000000', '0x043C0000', 'PSRAM 3.75 MiB (main RAM; kern at 0x04000100, app above)'),
    ('0x043C0000', '0x043CB000', 'PSRAM reserved hole 44 KiB'),
    ('0x043CB000', '0x04400000', 'PSRAM extended region 212 KiB'),
    ('0x08000000', '0x08500000', 'DSP/shared memory window 1 (5 MiB mapped @ 0x043CB000)'),
    ('0x08500000', '0x08900000', 'DSP/shared memory window 2 (4 MiB mapped @ 0x40002000)'),
    ('0x20500000', '0x20501000', 'AHB2APB bridge / IRQ controller (INTC) + chip ID reg 0x205003FC'),
    ('0x40000000', '0x40003000', 'DSP mailbox / shared control area (0x400005E8 mail, 0x40002000)'),
    ('0x80000000+', '-', 'Peripheral MMIO space (see mmio_registers.csv)'),
]
with open(f'{OUT}/memory_map.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['start', 'end', 'description'])
    w.writerows(mem)

# ============ 5. flash_chips_supported.csv ============
with open(f'{OUT}/flash_chips_supported.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['index', 'jedec_id', 'layout', 'config_ptr_flash_addr'])
    for i in range(24):
        o = 0x64 + i * 0x1C
        jid = u32(o)
        lay = u32(o + 4)
        cfg = u32(o + 8)
        w.writerow([i, f'0x{jid:06X}', f'0x{lay:X}', f'0x{cfg:08X}'])

# ============ 6. boot_init_segments.csv ============
fns = {0x5B8: 'copy', 0x55C: 'lzdec3 (HW ZIP engine)', 0x5E0: 'zero'}
with open(f'{OUT}/boot_init_segments.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['index', 'src_flash', 'dst_addr', 'length', 'operation'])
    for i in range(7):
        o = 0x55C + i * 0x1C
        src, dst, ln, fn = u32(o), u32(o + 4), u32(o + 8), u32(o + 12)
        w.writerow([i, f'0x{src:06X}', f'0x{dst:08X}', f'0x{ln:X}', fns.get(fn, f'fn_0x{fn:X}')])

# ============ 7. device_tree.csv ============
with open(f'{OUT}/device_tree.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['index', 'flash_offset', 'module_name', 'parent_bus', 'enable_fn', 'isr', 'isr_ack'])
    off = 0x308C0
    i = 0
    while off < 0x32000:
        name = cstr(off + 4)
        if not name or not all(31 < ord(c) < 127 for c in name):
            break
        parent = cstr(off + 0x14)
        p1, isr, isr2 = u32(off), u32(off + 0x30), u32(off + 0x34)
        w.writerow([i, f'0x{off:06X}', name, parent,
                    f'0x{p1:06X}' if p1 else '-', f'0x{isr:06X}', f'0x{isr2:06X}'])
        off += 0x40
        i += 1

# ============ 8. irq_map.csv ============
tb_names = []
o = 0x42568
while o < 0x427C0:
    e = data.find(b'\0', o)
    s = data[o:e].decode('ascii', 'replace')
    if s: tb_names.append(s)
    o = e + 1
with open(f'{OUT}/irq_map.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['irq_number', 'tb_name (main firmware table @0x42568)', 'notes'])
    notes = {0: 'special / unused', 1: 'software interrupt', 2: 'host->DSP comm RX',
             3: 'DSP->host comm TX', 21: 'DSP mailbox', 33: 'VoiceBand Codec',
             34: 'ADI analog-die interface', 35: 'analog die (charger/PMIC events)',
             44: 'ZIP HW engine 0 (deflate)', 45: 'ZIP HW engine 1 (deflate)',
             47: 'ARM7 watchdog'}
    for i, n in enumerate(tb_names):
        w.writerow([i, n, notes.get(i, '')])

# ============ 9. clock_tree.csv ============
clocks = [
    ('CLK_32K', '32.768 kHz', 'low-power sleep clock, RTC domain'),
    ('26M_XTL', '26 MHz', 'main crystal oscillator'),
    ('MPLL', '-', 'main PLL'),
    ('CLK_624M', '624 MHz', 'PLL output'),
    ('CLK_312M', '312 MHz', 'CPU max frequency'),
    ('CLK_249M6', '249.6 MHz', 'CPU frequency step'),
    ('CLK_208M', '208 MHz', 'CPU frequency step'),
    ('CLK_156M', '156 MHz', 'bus frequency'),
    ('CLK_124M8', '124.8 MHz', 'derived'),
    ('CLK_104M', '104 MHz', 'CPU frequency step'),
    ('CLK_89M1', '89.1 MHz', 'UART-friendly frequency'),
    ('CLK_78M', '78 MHz', 'derived'),
    ('CLK_62M4', '62.4 MHz', 'derived'),
    ('CLK_48M', '48 MHz', 'USB clock'),
    ('CLK_26M_MPLL', '26 MHz (PLL-derived)', 'clock domain'),
    ('CLK_24M', '24 MHz', 'derived'),
    ('CLK_13M_MPLL', '13 MHz (PLL-derived)', 'clock domain'),
    ('CLK_12M', '12 MHz', 'derived'),
    ('CLK_6.5M_MPLL', '6.5 MHz (PLL-derived)', 'clock domain'),
    ('CLK_48K', '48 kHz', 'audio sample clock'),
]
with open(f'{OUT}/clock_tree.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['clock_name', 'frequency', 'notes'])
    w.writerows(clocks)

# ============ 10. lcd_panels.csv ============
lcds = []
for i in range(10):
    o = 0x3E7DBC - 0x042E4A2C if False else None
# LCD configs live in decompressed FDL1 data; use the scan output addresses (RAM)
lcd_scan = [
    (0x008552, 0x409C6E8), (0x009300, 0x409C5B0), (0x009305, 0x409C888),
    (0x009306, 0x409C8F0), (0x009307, 0x409C820), (0x009340, 0x409C958),
    (0x009341, 0x409C750), (0x003033, 0x409C7B8), (0x000040, 0x409C618),
    (0x008901, 0x409C680),
]
with open(f'{OUT}/lcd_panels.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['lcd_controller_id', 'init_data_addr (RAM)', 'note'])
    for jid, addr in lcd_scan:
        w.writerow([f'0x{jid:06X}', f'0x{addr:08X}', 'supported panel (init sequence in RAM after boot init)'])

# ============ 11. build_info.csv ============
info = [
    ('Boot block version', 'Spreadtrum Boot Block version 3.0', 'flash 0x2FD10'),
    ('FDL1 build date', 'May 30 2013', 'flash 0x18E2A area'),
    ('Chip', 'Spreadtrum SC6531DA (chip id 0x65310001)', 'flash 0x4BDC cmp + 0x205003FC reg'),
    ('Chip family', 'SC6531 / SC6531BA / SR1131 / SR1131BA supported', 'flash 0x2F380-0x2F3BC'),
    ('Product config', 'CUSTOMER_Y3A_KF_MIXX_2N1_VIB_32_BDKG_240X320', 'kern.bin 0x4BD0 area'),
    ('RTOS', 'ThreadX (ARM kernel) + RTOS/source/src/c/threadx_*.c', 'strings'),
    ('NOR flash', 'GigaDevice GD25Q16CS / JEDEC 0xC86016, 4 MiB', 'HGAM.CFS @0x468'),
    ('RAM', '4 MB (32 Mbit) PSRAM', 'fphelper guess + memory_map'),
    ('Audio codec', 'Spreadtrum internal VBC + clone codec (CLONE_CODEC)', 'strings'),
    ('Modem', 'GSM/GPRS class 12 (CMWAP/CMNET + Airtel India provisioning)', 'NV strings'),
]
with open(f'{OUT}/build_info.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['item', 'value', 'source'])
    w.writerows(info)

print('structured CSVs written to', OUT)
for fn in sorted(os.listdir(OUT)):
    print(' ', fn)
