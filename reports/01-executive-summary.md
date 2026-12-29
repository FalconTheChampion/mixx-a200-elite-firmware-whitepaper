# 01 — Executive Summary

## Purpose and scope

This whitepaper records a static reverse-engineering study of firmware attributed to the **MIXX A200 Elite** feature phone and the **Spreadtrum/UNISOC SC6531DA** family. The review initially covered a public-analysis archive and a private archive of nine decompressed image/segment files. The original raw 4 MiB dump and 16 MiB probe were then supplied separately for a follow-up audit on 30 December 2026.

The raw 16 MiB probe is exactly four byte-identical repetitions of the 4 MiB dump. The 4 MiB raw-image SHA-256 is `24083962dda13e813cffef08fb1fe6eb732206cdbaf3e40194051f32172ff6a4`; the 16 MiB probe SHA-256 is `1768dc560eaa341c70b707037ae12c84eddb0c250df12cb997ec742c9a1b31b4`. All 1,173 chunk-offset entries and all recorded chunk-header fields match the raw bytes. The raw images are not included in this public repository.

The nine image/segment files have now been reproduced from the raw 4 MiB dump using the repository pipeline. Every generated file matches the corresponding private archive image byte-for-byte and all nine SHA-256 manifest entries pass. The same pipeline accepts the 16 MiB probe after verifying its four identical 4 MiB quarters. The generated binaries remain private; only hashes and extraction tooling are published.

This is a **static reverse-engineering and format-analysis report**, not a source-code decompilation. Disassembly and string/constant analysis do not recover original source code, comments, types, or full control-flow intent.

## Device identity and reported build

| Property | Reported value | Evidence class |
|---|---|---|
| Product | MIXX A200 Elite | handset identification supplied with the project |
| SoC family | Spreadtrum SC6531 | firmware strings / device-table interpretation |
| Chip ID | `0x65310001` | candidate identification path in the now-available raw boot image; exact SoC mapping still needs primary vendor documentation |
| Board/build token | `CUSTOMER_Y3A_KF_MIXX_2N1_VIB_32_BDKG_240X320` | reported string in `kern.bin`; full string inventories removed from public package |
| Boot banner | `Spreadtrum Boot Block version 3.0` | short firmware string excerpt |
| RTOS family | ThreadX-compatible / ThreadX-derived indicators | `TX_*` strings and source-path-like strings; exact vendor build not established |
| Display class | 240×320 product token; ten panel IDs reported | build token and reported LCD configuration table |
| NOR | GigaDevice JEDEC bytes `C8-60-16`; configured size 4 MiB | raw `HGAM.CFS` fields at `0x468`; U-Boot maps this ID to the GD25LQ32 family [R15–R16]; exact suffix/package unconfirmed |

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
6. **NV and user-volume regions.** The raw image contains two NV/configuration candidate areas and a separately verified FAT12 BPB at `0x3EC3D6`. The exact NV item schema and copy relationships remain unresolved. Raw record bytes, full extracted strings, filenames, personal artifacts and user data remain excluded.
7. **Boot-integrity conclusions remain open.** Absence of a signature marker in a static image is not proof that the immutable BootROM performs no verification. Chapter 14 therefore records observations and explicit unknowns rather than claiming “zero secure boot.”

## Contents

- `reports/` — 18 chapters including technical analysis, evidence confidence, limitations and validation plan.
- `data/` — minimized CSVs; schema and evidence caveats are documented in [`../data/README.md`](../data/README.md).
- `scripts/legacy-exploratory/` — historical scripts from the exploratory analysis; not represented as a fully reproducible release pipeline.
- `scripts/reproduce_from_raw.py` — regenerates the nine private images from the raw dump.
- `scripts/analyze_raw_flash.py` — regenerates privacy-minimized raw structure and chunk datasets.
- `scripts/verify_release.py` — local verifier for the public package and private image directory.
- `REFERENCES.md`, `CREDITS.md`, `THIRD_PARTY_NOTICES.md`, `LICENSE-GUIDE.md` — source and license attribution.

## Release position

This package is a **research draft for technical review**. Raw-to-image reproduction is now demonstrated and scripted, but the report is not a legal clearance certificate, a silicon datasheet, or a claim that all register interpretations have been independently validated. Keep original firmware dumps and decompressed images private unless you obtain the relevant distribution permissions. See `NOTICE`, `LICENSE-GUIDE.md`, `audit/validation-report.md`, and chapter 15 before publication.
