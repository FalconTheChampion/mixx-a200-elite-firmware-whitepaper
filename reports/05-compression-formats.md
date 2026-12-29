# 05 — Compression Formats: Stone Images and LZMA-SPD

## Scope

The supplied private archive contains decompressed images and a 1,173-row chunk inventory. All nine listed image/segment files match the SHA-256 manifest. The original raw flash dump was not included in the audit upload, so this review did not independently execute `fphelper` against the raw image. The unpacking ecosystem and format interpretation are attributed to the upstream projects [R1–R3].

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

The CSV includes flash offsets, properties byte, dictionary-size field, uncompressed-size field, trailer bytes and compressed-stream offset. Its rows are an inventory, not a proof that every chunk passed an independent per-chunk checksum test during this audit.

## LZMA-SPD stream variant

The upstream tooling identifies a Spreadtrum LZMA variant often called **LZMA-SPD** or **LZMA-SPRD** [R1–R3]. The prior project notes describe a modified literal-decoding path in which literals following matches do not use the standard matched-literal model. This is consistent with the purpose of the `LZMA_SPRD_HACK` path named in `fphelper`, but this whitepaper intentionally describes the behavior at a high level rather than reproducing third-party source code.

A conventional `.lzma`/LZMA-alone decoder may fail on a stream using this variant or on a stream whose wrapper/trailer has not been removed correctly. Failure of a generic decoder is not, by itself, proof of an algorithmic modification; wrapper offsets, properties, dictionary size and stream bounds must also be checked. XZ Utils' `lzcat` is a useful baseline for ordinary LZMA-alone data [R8], not a reference implementation for Spreadtrum's modification.

## Hardware engine references

The previous analysis associates device-tree labels `LZMA`, `LZMA1`, `ZIP0` and `ZIP1` with compression engines. Candidate register references around `0x82001600` are discussed in chapter 07. The project does not provide a vendor register manual, and this audit cannot validate register bitfields against silicon; names such as “start”, “done” and “error” remain driver-derived interpretations.

## Reproduction route

The upstream `spreadtrum_flash` README documents support for SC6530/SC6531DA feature-phone flash dumps and describes the custom FDL flow [R1]. Its `fphelper` component is the external unpacker credited by this project. `bzpwork` provides independent stone-image packing/unpacking reference material [R2]. UniFlash documents `ps.bin`, optional `kern.bin`, `user.bin` and `rsrc.bin` extraction from stone images [R3].

The current public package does not include the raw dump and the legacy scripts are not a complete end-to-end pipeline; therefore the command sequence in older drafts should be treated as a suggested workflow, not as a verified one-command reproducibility guarantee.

## Open format questions

- Exact meaning, byte order and algorithm for the three bytes after the LZMA-alone-style 13-byte header.
- Whether each chunk's checksum covers compressed data, decompressed data, or a larger logical block.
- Exact padding rules at chunk and container boundaries.
- Which hardware engine is used for each block in normal boot, versus during FDL operation.
- Whether all firmware variants on SC6531, SC6531DA and adjacent chips share the same properties and decoder modification.
