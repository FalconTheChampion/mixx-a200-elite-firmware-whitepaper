# 05 — Compression Formats: Stone Images and LZMA-SPRD

## Scope and verified result

The raw 4 MiB flash image was decoded independently in a clean temporary workspace using the documented Spreadtrum LZMA-SPRD decoder logic referenced by `fphelper`. The resulting nine image/segment files were compared byte-for-byte with the previously supplied private extraction archive: **all nine matched their SHA-256 manifest entries**. The same pipeline also accepted the 16 MiB probe after verifying its four identical 4 MiB quarters.

The public repository contains the whitepaper, supporting datasets, references, notices, hashes and minimized structural metadata. Raw dumps and decompressed firmware binaries remain private and must be supplied locally to reproduce the extraction.

## Container hierarchy

The firmware uses the Spreadtrum “stone image” family of containers. The structures observed in this dump include `TRAPGAMI`, `DRPS`, `COLB`, `CAPN`, and block labels `IMAG`, `user` and `rSso`. The format family and decoding approach are cross-referenced against `spreadtrum_flash`, `bzpwork` and UniFlash [R1–R3]. Do not assume that every marker or field layout is identical across all Spreadtrum/UNISOC generations.

## CAPN chunk layout

The two compressed containers are:

| Container | CAPN header | Offset table | Chunks | Decoded bytes |
|---|---:|---:|---:|---:|
| `user` | `0x04D640` | `0x287C7C` | 856 | 3,504,272 |
| `rSso` | `0x2889DC` | `0x323870` | 317 | 1,296,724 |
| **Total** | — | — | **1,173** | **4,800,996** |

All 1,173 relative-offset entries and all chunk headers match the raw dump. The chunk header is interpreted as:

| Relative byte offset | Field | Observed value / interpretation |
|---:|---|---|
| `+0x00` | LZMA properties | `0x5A` |
| `+0x01..+0x04` | Dictionary size (little-endian) | `0x01000000` bytes |
| `+0x05..+0x0C` | Uncompressed size (little-endian 64-bit) | Usually 4096 bytes; final chunks are shorter |
| `+0x0D` | Header sentinel | `0x00` |
| `+0x0E..+0x11` | Range-coder initial code bytes | Four bytes, passed to the decoder as part of its input header |
| `+0x12` onward | Range-coded data | Compressed payload following the 18-byte decoder header |

The previous CSV column called `compressed_stream_offset` pointed into the range-coder initialization bytes. The regenerated CSV now distinguishes the decoder input offset, range-coder initialization offset and compressed payload offset. The final chunk spans terminate at the start of the CAPN offset table: user chunk 855 is 780 bytes; rSso chunk 316 is 584 bytes. The three bytes previously called a “trailer” are not described as a checksum; the full four-byte range-coder initialization field is now recorded.

## LZMA-SPRD decoding

The upstream `fphelper` decoder exposes a Spreadtrum-specific `LZMA_SPRD_HACK` path. In that mode, literal decoding bypasses the standard matched-literal context after a match. A generic LZMA-alone decoder is therefore not a suitable decoder for this firmware variant.

During the validation audit, a temporary standalone C decoder helper adapted from the upstream `fphelper/lzmadec.h` implementation was used to verify the Spreadtrum-specific decoding behavior. The helper source is not distributed in this whitepaper repository. Its upstream provenance is documented in `REFERENCES.md` and `CREDITS.md`.

The kernel is a single LZMA-SPRD payload at `0x323D9C`, with packed span `0x5DF64` and decoded size `0xAAC00` (699,392 bytes). It decodes byte-for-byte to the supplied `kern.bin` hash.

## Boot-init decoding and keymap

The boot block and two init segments are copied directly from verified raw ranges. The compressed init payload at `0x487AC` is decoded with the Spreadtrum LZDEC3 token stream through `0x4D048`, producing 50,796 bytes (`0xC66C`) and matching `init_042e4a2c.bin`. `keymap.bin` is a 128-byte table at offset `0x99CCC` inside the decoded kernel; its output matches the private manifest.

The seven-row init-table semantic interpretation in `data/boot_init_segments_provisional.csv` remains provisional. Matching the extracted output bytes does not, by itself, validate every table field's role or runtime destination.

## Validation record

The extraction was validated against both supplied raw-image sizes in a temporary workspace. All nine outputs matched the private reference files byte-for-byte. The measured results and validation environment are recorded in `../audit/validation-report.md`.

No extraction software or firmware binaries are distributed in this repository.
## Hardware engine references and open questions

The previous analysis associates device-tree labels `LZMA`, `LZMA1`, `ZIP0` and `ZIP1` with compression engines. Candidate register references around `0x82001600` are discussed in chapter 07. No vendor register manual was supplied, so register bitfields and exact engine allocation remain unverified. Still open are the checksum semantics (if any) of surrounding container fields, padding rules across other firmware variants, and whether other SC6531-family devices use identical LZMA-SPRD parameters.
