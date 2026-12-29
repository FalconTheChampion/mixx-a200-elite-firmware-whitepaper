# 03 — Flash Layout and the "Stone Image" Container

## Physical vs. logical layout

The prior analysis reports a 4 MiB dump and a 16 MiB address-space probe, with four identical 4 MiB quarters. Neither raw dump was included in the two archives supplied for this audit, so this review cannot recompute the quarter hashes. Treat the 4 MiB physical-device conclusion as a reported interpretation pending verification against the original raw files and the flash datasheet.

## Top-level 4 MiB map

| Range | Content |
|---|---|
| `0x000000–0x042970` | **`ps.bin`** — boot block (FDL1) + embedded tables |
| `0x042970–0x04D630` | boot init data (segments copied/lzdec3-decompressed/zeroed at startup) |
| `0x04D630–0x2889DC` | **`user` BZP archive** (CAPN, 856 LZMA chunks → `user.bin` 3,504,272 B) |
| `0x2889DC–0x323D8C` | **`rSso` resources** (CAPN, 317 chunks → `rsrc.bin` 1,296,724 B) |
| `0x323D8C–0x381D00` | **`IMAG` kernel** BZP (1 block → `kern.bin` 699,392 B) |
| `0x381D00–0x382000` | archive headers (`COLB`/`IMAG` at `0x381D00`) + end markers |
| `0x382000–0x3A8000` | erased (0xFF) |
| `0x3A8000–0x3E5000` | NV / calibration (3 copies of the audio/calibration/APN data) |
| `0x3EC000–0x400000` | user FAT12 filesystem (OEM label `SPRD`, folders EBOOK/PHOTOS/MYMUSIC/VIDEO/VCARD/OTHERS/ALARM/SYSTEM) |

## The stone image hierarchy

The container format ("stone image") nests four levels. All magic values
below are little-endian on disk and read like reversed ASCII — a quirk of
the original Spreadtrum packer.

### 1. `TRAPGAMI` — download-file config (`s_download_file_config`)

At flash `0x3E8`, the byte sequence `TRAP`+`GAMI` ("IMAGPART" reversed)
introduces the image directory:

```
+0x00  u32[2]  magic "TRAPGAMI"
+0x08  u32      imag   = 0x00323D8C   offset of the kernel (IMAG) BZP archive
+0x0C  u32      rsso   = 0x0004D630   offset of the resources/user BZP archive
+0x10  u32      bdsp   = 0xFFFFFFFF   (unused)
+0x14  u32      code   = 0xFFFFFFFF   (unused)
+0x18  u32[24]  EX[24] = all 0xFF     (unused extension slots)
```

### 2. `DRPS` — BZP archive header (`s_BzpFileHeader`)

Each archive starts with bytes `DRPS` ("SPRD"):

```
+0x00  u32  magic "DRPS" (a.k.a. SPRD)
+0x04  u32  type           (0)
+0x08  u32  blocks_offset  offset (from archive start) of the block-header table
+0x0C  u32  n_blocks       number of blocks
```

Two archives exist: `0x4D630` (user+rSso, 2 blocks) and `0x323D8C`
(kernel, 1 block). Block headers (`COLB` = "BLOC") live at the **end** of
each archive:

```
COLB: +0x00 magic "COLB"   +0x04 id   +0x08 data_offset
      +0x0C packed_size    +0x10 pac_size (uncompressed)
```

Block IDs seen: `"user"` (`0x75736572`), `"rSso"` (`0x7253736F`),
`"IMAG"` (`0x494D4147`).

### 3. `CAPN` — NPAC compressed container (`s_npacHeader`)

```
+0x00  u32  magic "CAPN" ("NPAC" reversed)
+0x04  u32  flags                  (0)
+0x08  u32  compressed_data_size   size of all chunk data (offset of the table)
+0x0C  u32  n_blocks               number of chunks
+0x10       chunk data (back-to-back)
…           chunk offset table: n_blocks × u32, relative to CAPN header
```

### 4. LZMA chunks

The prior parser records a 16-byte per-chunk prefix/metadata area followed by the LZMA-SPD payload. The reported fields are a properties byte (`0x5A`), a 32-bit dictionary size (`0x01000000`), a 64-bit output-size field, and three trailer/metadata bytes. The precise interpretation and checksum algorithm of those final three bytes remain unverified; do not label them as a CRC until the checksum is independently reproduced. See chapter 05 and `data/compression_chunks.csv`.

Chunk inventory (all 1,173 rows in `data/compression_chunks.csv`):

| Container | Chunks | Uncompressed | Chunk stream region |
|---|---|---|---|
| `user` | 856 | 3,504,272 B | `0x4D650–0x287C7C` |
| `rSso` | 317 | 1,296,724 B | `0x2889EC–0x323870` |

## Inside `ps.bin`

The boot block itself embeds its own configuration tables — these are the
tables FDL1 consults at boot (offsets are flash offsets):

| Offset | Table |
|---|---|
| `0x60` | 24-entry supported NOR-flash chip table |
| `0x3E8` | `TRAPGAMI` image directory |
| `0x468` | `HGAM.CFS` flash chip-select info (JEDEC `0xC86016`, 4 MiB) |
| `0x554` | boot **init segment table** (7 entries: copy / lzdec3 / zero) |
| `0x2DCC8` | SoC memory map descriptors |
| `0x2FFCC` | GPIO pinmux table (ends `0x3048C`) |
| `0x308C4` | device/bus tree, 50 modules (chip `SC6531`) |
| `0x42568` | 48-entry interrupt name table (`TB_*_INT`) |
| `0x2FD10` | banner "Spreadtrum Boot Block version 3.0" |

## NV / calibration region

Earlier notes reported NV/calibration-related regions in the tail of flash, but the previous parser emitted many false-positive records from erased gaps and the old NV CSV included raw record bytes. That CSV has been removed. Only provisional region notes remain in `data/nv_region_summary.csv`; the NV item format, duplicate-copy relationships and exact boundaries require a fresh parse of the raw dump.


**Prior-art references:** the stone-image hierarchy and LZMA-SPD naming are cross-checked against the independent `bzpwork` and `spreadtrum_flash` projects [R1–R3]. Those projects are references, not sources of firmware content for this repository.
