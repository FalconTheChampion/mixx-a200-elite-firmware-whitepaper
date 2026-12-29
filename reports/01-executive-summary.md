# 01 — Executive Summary

## Purpose and scope

This whitepaper records a static reverse-engineering study of firmware attributed to the **MIXX A200 Elite** feature phone and the **Spreadtrum/UNISOC SC6531DA** family. The analysis material supplied for this audit consisted of:

- a public-analysis archive containing reports, scripts, CSVs and a decompressed-image hash manifest;
- a private archive containing nine decompressed image/segment files and a copy of the chunk inventory.

The private archive's nine binary files match every corresponding SHA-256 entry in the public manifest. The raw 4 MiB flash dump and raw 16 MiB probe were **not** included in the two uploaded archives used for this audit. Consequently, the raw flash hashes, quarter-mirroring claim, and all raw-offset interpretations remain reported findings rather than independently recalculated results in this review.

This is a **static reverse-engineering and format-analysis report**, not a source-code decompilation. Disassembly and string/constant analysis do not recover original source code, comments, types, or full control-flow intent.

## Device identity and reported build

| Property | Reported value | Evidence class |
|---|---|---|
| Product | MIXX A200 Elite | handset identification supplied with the project |
| SoC family | Spreadtrum SC6531 | firmware strings / device-table interpretation |
| Chip ID | `0x65310001` | earlier analysis of code reading `0x205003FC`; raw dump not available in this audit |
| Board/build token | `CUSTOMER_Y3A_KF_MIXX_2N1_VIB_32_BDKG_240X320` | reported string in `kern.bin`; full string inventories removed from public package |
| Boot banner | `Spreadtrum Boot Block version 3.0` | short firmware string excerpt |
| RTOS family | ThreadX-compatible / ThreadX-derived indicators | `TX_*` strings and source-path-like strings; exact vendor build not established |
| Display class | 240×320 product token; ten panel IDs reported | build token and reported LCD configuration table |
| NOR | 4 MiB GigaDevice-compatible part, reported JEDEC `0xC86016` | reported `HGAM.CFS` structure; datasheet confirmation not performed |

## Decompressed image inventory

| Image | Bytes | SHA-256 (prefix) | Role as reported |
|---|---:|---|---|
| `ps.bin` | 272,752 | `887d650403a8…` | FDL1 / boot block |
| `kern.bin` | 699,392 | `c24c29a4ad91…` | kernel / OS image |
| `user.bin` | 3,504,272 | `9db208b65951…` | application / MMI image |
| `rsrc.bin` | 1,296,724 | `f4759aee0f33…` | application resources |
| `keymap.bin` | 128 | `c49210bce1a1…` | keypad mapping data |
| `init_04000000.bin` | 16 | `7be69ff4474b…` | boot-init segment |
| `init_040b0000.bin` | 24,108 | `81e7a6ae25dc…` | boot-init segment |
| `init_042e4a2c.bin` | 50,796 | `3ffb2a8f22c0…` | boot-init segment |
| `init_40000000.bin` | 1,512 | `e70186f08798…` | boot-init segment |

Full hashes are in [`../extracted/manifest.txt`](../extracted/manifest.txt). The private archive's `compression_chunks.csv` is byte-identical to the public copy (SHA-256 recorded in `audit/validation-report.md`).

## Principal findings (with qualifications)

1. **Spreadtrum “stone image” packaging.** The analysis reports `TRAPGAMI`, `DRPS`, `COLB`, `CAPN`, and `IMAG`/`user`/`rSso` markers. The terminology and known packing hierarchy are cross-checked against independent Spreadtrum unpacking projects [R1–R3].
2. **LZMA-SPD / LZMA-SPRD chunks.** The project reports 856 user chunks and 317 resource chunks (1,173 total) using the Spreadtrum-modified LZMA stream variant. The variant is documented by external tooling [R1–R3]; the exact per-chunk inventory is retained in `data/compression_chunks.csv`.
3. **Address candidates, not a complete silicon register manual.** The earlier pipeline finds address-like constants and code references. These are published as candidates, not as 619 fully verified MMIO registers. Semantic naming and bitfields remain incomplete.
4. **Peripheral and interrupt name tables.** The boot/main images contain module and interrupt-name tables. Their labels and table slots are preserved, but the CSVs explicitly distinguish observed records from hardware IRQ numbering and semantic interpretation.
5. **ThreadX indicators.** Strings are consistent with ThreadX-family components. The 19 selected short examples in `data/rtos_name_candidates.csv` are names to investigate, not proof of 19 or 941 instantiated runtime objects.
6. **NV and user-volume regions.** Earlier work reported NV/calibration regions and a small FAT12-like volume. Raw record bytes, full extracted strings, filenames, personal artifacts and user data have been removed from the public package. The summaries are marked provisional.
7. **Boot-integrity conclusions remain open.** Absence of a signature marker in a static image is not proof that the immutable BootROM performs no verification. Chapter 14 therefore records observations and explicit unknowns rather than claiming “zero secure boot.”

## Contents

- `reports/` — 18 chapters including technical analysis, evidence confidence, limitations and validation plan.
- `data/` — minimized CSVs; schema and evidence caveats are documented in [`../data/README.md`](../data/README.md).
- `scripts/legacy-exploratory/` — historical scripts from the exploratory analysis; not represented as a fully reproducible release pipeline.
- `scripts/verify_release.py` — path-independent local verifier for the public package and private image directory.
- `REFERENCES.md`, `CREDITS.md`, `THIRD_PARTY_NOTICES.md`, `LICENSE-GUIDE.md` — source and license attribution.

## Release position

This package is a **research draft for technical review**, not a legal clearance certificate and not yet a fully independently reproducible release. Keep original firmware dumps and decompressed images private unless you obtain the relevant distribution permissions. See `NOTICE`, `LICENSE-GUIDE.md`, `audit/validation-report.md`, and chapter 15 before publication.
