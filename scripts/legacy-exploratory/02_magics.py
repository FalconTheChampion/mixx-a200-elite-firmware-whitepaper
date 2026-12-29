#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Find SPD magic numbers and structural markers in the dump."""
import sys

def main(path):
    data = open(path, 'rb').read()
    magics = {
        'A5A55A5A (SPD compressed hdr)': b'\xa5\xa5\x5a\x5a',
        '5A5AA5A5 (variant)': b'\x5a\x5a\xa5\xa5',
        'A55AA5A5': b'\xa5\x5a\xa5\xa5',
        '5AA55AA5': b'\x5a\xa5\x5a\xa5',
        'ASCII "FDL"': b'FDL',
        'ASCII "fdl"': b'fdl',
        'ASCII "SHARK"': b'SHARK',
        'ASCII "shark"': b'shark',
        'ASCII "MIXX"': b'MIXX',
        'ASCII "SC6531"': b'SC6531',
        'ASCII "SPRD"': b'SPRD',
        'ASCII "Spreadtrum"': b'Spreadtrum',
        'LZMA props 5D000080': b'\x5d\x00\x00\x80',
        'LZMA props 5D000010': b'\x5d\x00\x00\x10',
        'LZMA props 5D000000': b'\x5d\x00\x00\x00',
        'LZMA props 240509': b'\x24\x05\x09',
        'gzip 1F8B': b'\x1f\x8b',
        'zlib 789C': b'\x78\x9c',
        'zlib 78DA': b'\x78\xda',
        'LZ4 magic': b'\x04\x22\x4d\x18',
        'PNG': b'\x89PNG',
        'JPEG FFD8FF': b'\xff\xd8\xff',
        'RIFF/WAV': b'RIFF',
        'MP3 ID3': b'ID3',
        'AMR magic "#!AMR"': b'#!AMR',
        'MIDI MThd': b'MThd',
        'BMP magic (BMxxxx0000)': b'\x42\x4d',
    }
    for name, pat in magics.items():
        offs = []
        i = 0
        while True:
            i = data.find(pat, i)
            if i < 0: break
            offs.append(i)
            i += 1
            if len(offs) > 400: break
        if offs:
            show = offs[:60]
            s = ', '.join(f'0x{o:06X}' for o in show)
            if len(offs) > 60: s += f' ... ({len(offs)} total)'
            print(f'{name:32s}: {s}')

if __name__ == '__main__':
    main(sys.argv[1])
