#!/usr/bin/env python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract ASCII strings (>=5 chars) with file offsets."""
import sys, re

def main(path, out):
    data = open(path, 'rb').read()
    pat = re.compile(rb'[\x20-\x7e]{5,}')
    with open(out, 'w') as f:
        for m in pat.finditer(data):
            s = m.group().decode('ascii')
            f.write(f"0x{m.start():06X}\t{s}\n")
    print(f"strings written to {out}")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
