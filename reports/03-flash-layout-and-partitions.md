# 03 — Flash Layout and the "Stone Image" Container

## 3.1 Raw-image verification

The follow-up audit inspected the uploaded `flash-4MiB.bin` and `flash-16MiB.bin` files directly.

| File | Size | SHA-256 |
|---|---:|---|
| `flash-4MiB.bin` | 4,194,304 bytes | `24083962dda13e813cffef08fb1fe6eb732206cdbaf3e40194051f32172ff6a4` |
| `flash-16MiB.bin` | 16,777,216 bytes | `1768dc560eaa341c70b707037ae12c84eddb0c250df12cb997ec742c9a1b31b4` |

The 16 MiB file consists of four byte-identical 4 MiB segments; each segment's SHA-256 equals the 4 MiB file's SHA-256. It therefore contains 4 MiB of unique captured data repeated four times. This proves the contents of the uploaded probe, but not the physical flash package marking by itself.

The boot image begins with eight repeated ARM-style vector stubs (`LDR PC, [PC, #0x18]`). The raw image also contains `TRAPGAMI` at `0x3E8`, `HGAM.CFS` at `0x468`, `DRPS` at `0x4D630` and `0x323D8C`, `CAPN` at `0x4D640` and `0x2889DC`, `COLB` directory records, and an AMR marker. The offsets below were checked against the raw 4 MiB bytes.

## 3.2 Non-overlapping 4 MiB flash map

The earlier `flash_layout.csv` incorrectly allowed the resource range to overlap the kernel range. The corrected map below separates block payloads, directory records and padding. The rows are contiguous and non-overlapping.

| Start | End (exclusive) | Size | Region |
|---:|---:|---:|---|
| `0x000000` | `0x042970` | 272,752 | `ps.bin` / boot block |
| `0x042970` | `0x04D630` | 44,224 | boot-init payload area |
| `0x04D630` | `0x2889DC` | 2,339,756 | DRPS #1 header and user CAPN block |
| `0x2889DC` | `0x323D64` | 635,784 | rSso CAPN block |
| `0x323D64` | `0x323D8C` | 40 | DRPS #1 two-entry COLB directory |
| `0x323D8C` | `0x323D9C` | 16 | DRPS #2 header |
| `0x323D9C` | `0x381D00` | 384,868 | IMAG kernel block payload |
| `0x381D00` | `0x382000` | 768 | kernel COLB metadata and padding |
| `0x382000` | `0x3A8000` | 155,648 | erased (`0xFF`) region |
| `0x3A8000` | `0x3D0000` | 163,840 | NV/configuration candidate A |
| `0x3D0000` | `0x3E5000` | 86,016 | NV/configuration candidate B |
| `0x3E5000` | `0x3EC3D6` | 29,654 | unclassified tail data |
| `0x3EC3D6` | `0x3FF7D6` | 78,848 | FAT12 volume |
| `0x3FF7D6` | `0x400000` | 2,090 | final padding |

The full map is in `data/flash_layout.csv`. The region `0x382000–0x3A8000` was checked byte-for-byte and is all `0xFF`. The region `0x3E5000–0x3EC3D6` contains non-erased spans, but the available parser evidence does not justify calling it a third NV copy.

## 3.3 TRAPGAMI download-file configuration

At `0x3E8`, the image contains the eight-byte marker `TRAPGAMI`. The two principal little-endian values following the marker are:

- `imag = 0x00323D8C`: start of DRPS archive #2, containing the IMAG/kernel block.
- `rsso = 0x0004D630`: start of DRPS archive #1, containing the user and rSso blocks.

The labels are retained as they appear in the structure. Do not infer that the `rsso` field points only to the resource CAPN: it points to the start of the combined user/resources DRPS archive.

## 3.4 DRPS archive and COLB block directories

DRPS archive #1 begins at `0x4D630`. Its header records a block-directory relative offset of `0x2D6734` and a count of two. Adding the relative offset to the archive base gives the directory at `0x323D64`.

The two 20-byte directory records at `0x323D64` and `0x323D78` have the `COLB` marker and reversed four-byte tags corresponding to `user` and `rSso`. Their observed relative block offsets and raw size/parameter fields are represented in `data/stone_image_structure.csv`. The field at `+0x10` is `0x1000` in both records; its precise semantics are not assumed here.

DRPS archive #2 begins at `0x323D8C`. Its header records a one-block directory relative offset of `0x5DF74`, which resolves to `0x381D00`. The IMAG kernel payload starts at `0x323D9C`, has a packed span of `0x5DF64` bytes, and ends at the directory. The kernel descriptor's output-size field is `0xAAC00` (699,392 bytes), matching the supplied `kern.bin` length. The extra fields in the kernel directory descriptor are retained as raw data; they are not given undocumented meanings.

## 3.5 CAPN containers and verified chunk offset tables

The user CAPN header starts at `0x4D640`. Its relative chunk-offset-table pointer is `0x23A63C`, so the table starts at `0x287C7C`. It contains 856 little-endian 32-bit offsets relative to the CAPN header. The table ends exactly at `0x2889DC`, where the next CAPN container begins.

The rSso CAPN header starts at `0x2889DC`. Its relative chunk-offset-table pointer is `0x9AE94`, resolving to `0x323870`. It contains 317 little-endian 32-bit relative offsets and ends exactly at `0x323D64`, where the DRPS #1 block directory begins.

All 856 user offsets and all 317 rSso offsets were compared with `data/compression_chunks.csv`; every entry matched the raw image. For every chunk, the regenerated CSV records fields checked against raw bytes: properties byte, dictionary-size field, 64-bit uncompressed-size field, zero sentinel byte and four range-coder initialization bytes. The LZMA decoder input begins at the chunk header (`+0x00`); the range-coder initialization bytes begin at `+0x0E`, and the following compressed payload begins at `+0x12` (18 bytes from the chunk header).

The terminal chunk spans, which had been recorded as zero in the earlier CSV because there was no next chunk row, are now calculated to the beginning of the relevant offset table:
- user chunk 855: `0x287970–0x287C7C`, size `0x30C` (780 bytes);
- rSso chunk 316: `0x323628–0x323870`, size `0x248` (584 bytes).

The uncompressed-size fields sum to 3,504,272 bytes for user and 1,296,724 bytes for rSso. Both containers have now been decoded from the raw image, and every output chunk completed with its declared size. The resulting `user.bin` and `rsrc.bin` match the private image archive byte-for-byte. The command and decoder provenance are documented in chapter 05.

## 3.6 NOR flash identity

The `HGAM.CFS` record at `0x468` contains the three JEDEC bytes `C8-60-16` and a configured capacity of `0x00400000` bytes. The 24-entry parameter table begins at `0x60`; its record at `0xC0` contains the same triplet. U-Boot's SPI NOR ID table maps `0xC86016` to the `gd25lq32` family [R16], and GigaDevice identifies GD25LQ32D as a 32-Mbit part [R15]. The earlier project label `GD25Q16CS` was incorrect. The exact suffix/package cannot be derived from this firmware record alone.

## 3.7 NV and FAT12 areas

Two tail regions, `0x3A8000–0x3D0000` and `0x3D0000–0x3E5000`, contain non-erased, structured-looking data and remain NV/configuration candidates. Their record schemas, copy relationship and item-level meanings have not been decoded in this pass. The next region, `0x3E5000–0x3EC3D6`, also contains data but is left unclassified rather than called a third NV copy.

The FAT12 volume begins at `0x3EC3D6`, where a valid boot-sector jump, `SPRD` OEM field and `0x55AA` boot signature are present. Its BPB declares 512-byte sectors, one sector per cluster, one reserved sector, one FAT, 512 root entries, one sector per FAT and 154 total sectors. The volume therefore spans 78,848 bytes and ends at `0x3FF7D6`. No filenames, directory entries, file contents or personal records are published.

## 3.8 Remaining limitations

The raw offsets, major markers, DRPS directory positions, CAPN offset tables, chunk headers and all nine extracted image/segment outputs are now directly checked. The exact semantics of all DRPS descriptor fields, NV records, some boot-init table fields and hardware registers remain open. See chapters 05, 16 and 17.
