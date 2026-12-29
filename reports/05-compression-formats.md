# 05 — Compression Formats: Stone Images and LZMA-SPD

## Scope

The private archive contains nine decompressed images/segments whose SHA-256 values match the public manifest. A follow-up audit also inspected the original raw 4 MiB dump and its 16 MiB repeated probe. It did not execute `fphelper` from raw flash in this pass, so decompression has not yet been independently reproduced. The unpacking ecosystem and format interpretation are attributed to the upstream projects [R1–R3].

## Container hierarchy

The previous analysis describes a hierarchy using the markers `TRAPGAMI`, `DRPS`, `COLB`, `CAPN` and block labels such as `IMAG`, `user` and `rSso`. The independent `bzpwork` and UniFlash projects also document Spreadtrum “stone image” packing and LZMA-SPD sections [R2–R3]. The exact offsets for this handset are recorded in `data/stone_image_structure.csv` and `data/flash_layout.csv`.

Do not assume that these marker names are universal across every Spreadtrum/UNISOC chipset generation. A structure definition inferred from one firmware family may not apply to a different platform or packer version.

## Chunk inventory

| Container | Chunks | Decompressed bytes | Status |
|---|---:|---:|---|
| `user` | 856 | 3,504,272 | counts/lengths from supplied chunk inventory and image manifest |
| `rSso` | 317 | 1,296,724 | counts/lengths from supplied chunk inventory and image manifest |
| **Total** | **1,173** | **4,800,996** | 1,173 is the sum of the two reported containers |

The two containers total **4,800,996 bytes** according to the supplied image inventory. The boot block and kernel are separate from these two containers.

The CSV includes flash offsets, properties byte, dictionary-size field, uncompressed-size field, three trailing metadata bytes and compressed-stream offset. All 1,173 relative offsets were compared with the two raw offset tables, and all 1,173 recorded chunk headers were compared field-by-field with raw bytes. Every comparison matched. The three trailing bytes are retained as metadata; they are not called a CRC because the checksum algorithm has not been established. The final chunk spans are now calculated to the offset-table starts (780 bytes for user chunk 855; 584 bytes for rSso chunk 316).


## Raw offset-table validation (follow-up audit)

- User CAPN base: `0x4D640`; offset table: `0x287C7C`; entries: 856.
- rSso CAPN base: `0x2889DC`; offset table: `0x323870`; entries: 317.
- Every table entry equals `flash_offset - CAPN_base` for the matching row in `data/compression_chunks.csv`.
- Every chunk's properties byte, dictionary-size field, 64-bit output-size field and three-byte trailer match the raw bytes.

The output-size fields sum to 3,504,272 bytes (`user.bin`) and 1,296,724 bytes (`rsrc.bin`). These size totals agree with the private image manifest's file lengths. They do not replace a fresh raw-to-output decompression test.

## LZMA-SPD stream variant

The upstream tooling identifies a Spreadtrum LZMA variant often called **LZMA-SPD** or **LZMA-SPRD** [R1–R3]. The prior project notes describe a modified literal-decoding path in which literals following matches do not use the standard matched-literal model. This is consistent with the purpose of the `LZMA_SPRD_HACK` path named in `fphelper`, but this whitepaper intentionally describes the behavior at a high level rather than reproducing third-party source code.

A conventional `.lzma`/LZMA-alone decoder may fail on a stream using this variant or on a stream whose wrapper/trailer has not been removed correctly. Failure of a generic decoder is not, by itself, proof of an algorithmic modification; wrapper offsets, properties, dictionary size and stream bounds must also be checked. XZ Utils' `lzcat` is a useful baseline for ordinary LZMA-alone data [R8], not a reference implementation for Spreadtrum's modification.

## Hardware engine references

The previous analysis associates device-tree labels `LZMA`, `LZMA1`, `ZIP0` and `ZIP1` with compression engines. Candidate register references around `0x82001600` are discussed in chapter 07. The project does not provide a vendor register manual, and this audit cannot validate register bitfields against silicon; names such as “start”, “done” and “error” remain driver-derived interpretations.

## Reproduction route

The upstream `spreadtrum_flash` README documents support for SC6530/SC6531DA feature-phone flash dumps and describes the custom FDL flow [R1]. Its `fphelper` component is the external unpacker credited by this project. `bzpwork` provides independent stone-image packing/unpacking reference material [R2]. UniFlash documents `ps.bin`, optional `kern.bin`, `user.bin` and `rsrc.bin` extraction from stone images [R3].

The public package intentionally excludes the raw dump. Although raw chunk offsets and headers are now independently verified, the legacy scripts are not a complete end-to-end pipeline and no fresh LZMA-SPRD decompression was executed in this follow-up. Any command sequence from older drafts remains a suggested workflow, not a verified one-command reproduction guarantee.

## Open format questions

- Exact meaning, byte order and algorithm for the three bytes after the LZMA-alone-style 13-byte header.
- Whether each chunk's checksum covers compressed data, decompressed data, or a larger logical block.
- Exact padding rules at chunk and container boundaries.
- Which hardware engine is used for each block in normal boot, versus during FDL operation.
- Whether all firmware variants on SC6531, SC6531DA and adjacent chips share the same properties and decoder modification.
