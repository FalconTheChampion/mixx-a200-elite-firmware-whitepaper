# Validation report

Audit date: 30 December 2026  
Repository commit reviewed: `11ce9d1093c6a25bb497fb454cf77f29e69aa8a7`

## Input archive hashes from the initial package audit

- Public analysis archive: `42f57744044e14018ebc6aef37e41a359f2a185cccc79c9c5def6f3fee52df24`
- Private decompressed-image archive: `afa58b8927d1ed0b3e56a180251ab042306b4ea0e84b382dfae7e74cd3450bb5`

## Raw dump files supplied in the follow-up audit

| Input | Size | SHA-256 |
|---|---:|---|
| `flash-4MiB.bin` | 4,194,304 bytes | `24083962dda13e813cffef08fb1fe6eb732206cdbaf3e40194051f32172ff6a4` |
| `flash-16MiB.bin` | 16,777,216 bytes | `1768dc560eaa341c70b707037ae12c84eddb0c250df12cb997ec742c9a1b31b4` |

The 16 MiB probe was split into four consecutive 4 MiB segments. Each segment is byte-for-byte identical to `flash-4MiB.bin` and has the same SHA-256. The 16 MiB file therefore contains four aliases of the same 4 MiB data image, not four distinct firmware copies.

## Raw container and chunk validation

- Confirmed the initial ARM-style vector pattern and located `TRAPGAMI` at `0x3E8`, `HGAM.CFS` at `0x468`, DRPS headers at `0x4D630` and `0x323D8C`, CAPN headers at `0x4D640` and `0x2889DC`, COLB directory records, and the FAT12 boot-sector structures.
- DRPS #1 block-directory pointer: archive base `0x4D630` plus relative offset `0x2D6734` resolves to `0x323D64`; block count is 2.
- DRPS #2 block-directory pointer: archive base `0x323D8C` plus relative offset `0x5DF74` resolves to `0x381D00`; block count is 1.
- User CAPN offset table: `0x287C7C`, 856 entries. All 856 entries match `flash_offset - 0x4D640` in `data/compression_chunks.csv`.
- rSso CAPN offset table: `0x323870`, 317 entries. All 317 entries match `flash_offset - 0x2889DC` in `data/compression_chunks.csv`.
- All 1,173 chunk header records match the raw image field-by-field: properties byte, dictionary-size field, 64-bit uncompressed-size field, and three trailing metadata bytes.
- All non-terminal `chunk_total_size` fields match the distance to the next chunk. The terminal spans are now derived to the offset-table starts: user chunk 855 is 780 bytes (`0x30C`); rSso chunk 316 is 584 bytes (`0x248`).
- Chunk output-size fields sum to 3,504,272 bytes for user and 1,296,724 bytes for rSso, matching the supplied `user.bin` and `rsrc.bin` lengths.

These checks verify the offset tables and raw chunk headers. They do not prove that every chunk successfully decompresses under the claimed LZMA-SPRD variant.

## Flash-device identification cross-check

- `HGAM.CFS` at `0x468` contains the JEDEC bytes `C8-60-16` and a configured capacity of `0x00400000` bytes.
- The 24-entry NOR parameter table at `0x60` contains a matching `C8-60-16` entry at record offset `0xC0`.
- U-Boot's SPI NOR ID table maps `0xC86016` to the `gd25lq32` family [R16]. GigaDevice identifies GD25LQ32D as a 32-Mbit device [R15].
- The earlier `GD25Q16CS` identification was inconsistent with the raw JEDEC triplet and has been removed. The exact suffix, package and physical chip marking are not established by the dump alone.

## FAT12 and tail-region validation

- FAT12 BPB begins at `0x3EC3D6` (not `0x3EC3D9`); it contains a valid `EB 3C 90` jump and `0x55AA` signature.
- BPB values: 512 bytes/sector, 1 sector/cluster, 1 reserved sector, 1 FAT, 512 root entries, 1 sector/FAT, 154 total sectors.
- The BPB-declared volume is 78,848 bytes and ends at `0x3FF7D6`.
- `0x382000–0x3A8000` is byte-for-byte `0xFF`.
- Two non-erased NV/configuration candidate regions were retained: `0x3A8000–0x3D0000` and `0x3D0000–0x3E5000`. Their item schemas and copy relationships are not established.
- `0x3E5000–0x3EC3D6` and the bytes after `0x3FF7D6` are left unclassified rather than being labelled a third NV copy or known padding.

## Private decompressed-image manifest

The nine files in `mixx-a200-decompressed-images-PRIVATE.zip` were previously hashed and all matched `extracted/manifest.txt`. Their hashes are unchanged in the public manifest. The raw chunk tables and headers now support the corresponding offsets and output-size totals, but this follow-up did not rebuild and execute `fphelper` from the raw image to independently regenerate each output binary.

## Public-package hygiene

- The public package contains no raw firmware dump or decompressed firmware binaries.
- Raw NV payload bytes, full string inventories, user directory entries, filenames and file contents remain excluded.
- Public CSVs were parsed and key fields reviewed. `flash_layout.csv`, `flash_chips_supported.csv`, `compression_chunks.csv`, `nv_region_summary.csv` and `fat_volume_summary.csv` required corrections after raw-file verification.
- `scripts/legacy-exploratory/` remains historical and path-bound; it is not a reproducible end-to-end pipeline.

## Not checked / still open

- A fresh full LZMA-SPRD decompression run from `flash-4MiB.bin`.
- Independent verification of every decoded image byte against the nine private image hashes from a rebuilt toolchain.
- Exact semantics of all DRPS auxiliary descriptor fields, the boot-init table, NV record formats and copy relationships.
- Silicon-confirmed SC6531DA register semantics, bitfields, IRQ numbering and peripheral mappings.
- Physical chip marking, package and suffix.
- Legal clearance for public redistribution of all firmware-derived technical metadata or excerpts.

## Result

The raw 4 MiB image and 16 MiB repeated probe are now directly verified. The main DRPS/CAPN chunk-offset tables and all 1,173 recorded chunk headers match the raw bytes. The repository should remain labelled **Research Draft** until the LZMA-SPRD extraction is reproducibly rebuilt and the remaining technical and rights questions are reviewed.
