#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract FAT12 filesystem listing, NV items, RTOS objects, BSL protocol info."""
import struct, csv, os, re, sys

DUMP = '/tmp/fw_extract/mixx-a200-elite-firmware-archive-main/dumps/flash-4MiB.bin'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/analysis_out'
data = open(DUMP, 'rb').read()
os.makedirs(OUT, exist_ok=True)

def u16(o): return struct.unpack_from('<H', data, o)[0]
def u32(o): return struct.unpack_from('<I', data, o)[0]

# ============ FAT12 filesystem, boot sector at 0x3EC3D9 ============
FAT_BASE = 0x3EC3D9
bs = FAT_BASE
oem = data[bs+3:bs+11].decode('ascii', 'replace')
bps = u16(bs+11); spc = data[bs+13]; rsvd = u16(bs+14); nfat = data[bs+16]
rootents = u16(bs+17); totsec16 = u16(bs+19); spf = u16(bs+22)
fatsz = spf * bps
root_dir = bs + rsvd*bps + nfat*fatsz
data_area = root_dir + rootents * 32
with open(f'{OUT}/fat_filesystem.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['path', 'attrs_hex', 'size_bytes', 'first_cluster', 'flash_offset_of_dir_entry'])
    def walk(dir_off, path, depth=0):
        if depth > 4: return
        for i in range(512):
            e = dir_off + i*32
            if e+32 > len(data): return
            name0 = data[e]
            if name0 == 0x00: return
            if name0 == 0xE5: continue
            attr = data[e+11]
            name = data[e:e+8].decode('ascii','replace').strip()
            ext = data[e+8:e+11].decode('ascii','replace').strip()
            longname = name + ('.'+ext if ext and ext != '   ' else '')
            if attr & 0x0F == 0x0F:  # LFN entry
                continue
            if attr & 0x10:  # directory
                clus = u16(e+26) | (u16(e+20) << 16)
                w.writerow([path + longname + '/', f'0x{attr:02X}', 0, clus, f'0x{e:06X}'])
                if clus >= 2 and depth < 3:
                    sub = data_area + (clus-2)*spc*bps
                    walk(sub, path + longname + '/', depth+1)
            else:
                size = u32(e+28)
                clus = u16(e+26) | (u16(e+20) << 16)
                w.writerow([path + longname, f'0x{attr:02X}', size, clus, f'0x{e:06X}'])
    walk(root_dir, '/')
print('FAT12 parsed: OEM', repr(oem), 'bps', bps, 'rootents', rootents, 'spf', spf)

# ============ NV items: records (id:u16, crc:u16, id:u16, size:u16) ============
with open(f'{OUT}/nv_items.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['partition', 'flash_offset', 'item_id', 'crc_field', 'size_field', 'record_bytes_hex'])
    for pstart, plabel in [(0x3B8000,'NV1'), (0x3C0000,'NV2'), (0x3F0000,'NV3'), (0x3F8000,'NV4')]:
        o = pstart
        end = pstart + 0x8000
        while o + 8 <= min(end, len(data)):
            a, c, b_, d = u16(o), u16(o+2), u16(o+4), u16(o+6)
            if a == 0 and c == 0 and b_ == 0 and d == 0:
                o += 8
                continue
            if a == b_ and a != 0:  # id repeats at +0/+4
                w.writerow([plabel, f'0x{o:06X}', f'0x{a:04X}', f'0x{c:04X}', d,
                            data[o:o+16].hex()])
                o += 8
            else:
                o += 2  # resync scan

# ============ RTOS objects (task/mutex/timer/queue names) ============
rx = re.compile(rb'[\x20-\x7e]{4,}')
pat = re.compile(rb'^[A-Za-z_][A-Za-z0-9_ .]{2,28}$')
kw = re.compile(rb'(TIMER|MUTEX|TASK|QUEUE|SEM|EVENT|_SRV|Q_|T_|P_|_INT$|HISR|hisr|SEM$|MUTEX$)')
objs = set()
for img, path in [('kern','/tmp/kern.bin'), ('user','/tmp/user.bin'), ('ps','/tmp/ps.bin')]:
    d = open(path,'rb').read()
    for m in rx.finditer(d):
        s = m.group()
        if kw.search(s) and pat.match(s):
            objs.add((s.decode('ascii'), img))
with open(f'{OUT}/rtos_objects.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['name', 'kind', 'image_found_in'])
    kinds = [('TIMER','timer'), ('MUTEX','mutex'), ('QUEUE','queue'), ('_SRV','service task'),
             ('TASK','task'), ('SEM','semaphore'), ('EVENT','event'), ('HISR','hisr')]
    for name, img in sorted(objs):
        kind = 'other'
        for k, lbl in kinds:
            if k in name: kind = lbl; break
        w.writerow([name, kind, img])

# ============ BSL protocol ============
bsl = [
    ('0x00', 'BSL_CMD_CONNECT', 'Host queries device; device replies with version string ("Spreadtrum Boot Block version 3.0" area, 0x22 bytes)'),
    ('0x01', 'BSL_CMD_START_DATA', 'Host sends download start: dest addr (r5=[ctx+4]) + size (r6=[ctx+8]) — used to stage FDL2 into PSRAM 0x0414DC00'),
    ('0x02/0x03', 'BSL_CMD_MID_DATA / END_DATA', 'Data chunks written to RAM via handler 0x13D56; state 4 = EXEC'),
    ('0x04', 'BSL_CMD_END_DATA / EXEC', 'Jumps to downloaded image entry via 0x2CF60 (disable IRQs, remap, branch)'),
    ('0x5A/0xA5', 'frame sync bytes', 'Packet framing: 0x7E sync bytes; 0x40-byte headers seen in FDL1 state machine'),
    ('USB', 'VID_1782 & PID_4D00', 'USB download-mode identification (BSL over USB bulk, endpoints ep1-ep4-bulk)'),
    ('UART', 'auto-baud', 'BSL over UART with auto baud detection; UART base 0x81021000 area'),
]
with open(f'{OUT}/bsl_protocol.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['code', 'command', 'behavior (from FDL1 reverse engineering)'])
    w.writerows(bsl)

print('done')
for fn in sorted(os.listdir(OUT)):
    print(' ', fn)
