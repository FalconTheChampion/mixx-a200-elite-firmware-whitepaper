# MIXX A200 Elite — Firmware Reverse-Engineering Whitepaper

A static-analysis research dossier documenting firmware attributed to the MIXX A200 Elite keypad phone and the Spreadtrum SC6531DA family.

> **Research draft.** This document is not a vendor datasheet, source-code decompilation, security certification or legal clearance opinion. Several hardware interpretations and publication questions remain unresolved.

## Research summary

The study examines the firmware's flash organization, boot process, compression formats, memory layout, peripheral references, interrupt tables, RTOS indicators, download protocol, non-volatile storage and security-related observations.

The raw-image audit established the following:

- The 16 MiB probe contains four byte-identical repetitions of the 4 MiB image.
- The firmware contains Spreadtrum stone-image structures, including TRAPGAMI, DRPS, COLB and CAPN.
- The two CAPN containers contain 856 user chunks and 317 resource chunks.
- All 1,173 recorded chunk offsets and header fields were checked against the raw image.
- Nine extracted image/segment outputs matched the supplied private reference files byte-for-byte during validation.
- The NOR identifier C8-60-16 maps to the GD25LQ32 family; the exact physical chip suffix and package remain unconfirmed.

These are sample-specific findings, not universal specifications for every SC6531-family device.

## Whitepaper chapters

| Chapter | Subject |
|---:|---|
| 01 | Executive summary |
| 02 | Device identity and SoC evidence |
| 03 | Flash layout and partitions |
| 04 | Boot chain |
| 05 | Compression formats and stone-image structures |
| 06 | Memory map |
| 07 | Register and address candidates |
| 08 | Analog-die and system-register windows |
| 09 | Interrupt architecture |
| 10 | Peripherals |
| 11 | RTOS and ThreadX indicators |
| 12 | BSL download protocol |
| 13 | Non-volatile storage and filesystem |
| 14 | Security assessment |
| 15 | Methodology, tools, attribution and legal limitations |
| 16 | Evidence model |
| 17 | Open questions and validation plan |
| 18 | Archive audit and publication checklist |

## Supporting research material

- `reports/` — the 18 whitepaper chapters.
- `data/` — supporting CSV and JSON evidence datasets.
- `audit/validation-report.md` — raw-image validation, integrity checks and research limitations.
- `extracted/manifest.txt` — SHA-256 reference values for private extracted images.
- `REFERENCES.md` — external technical and legal references.
- `CREDITS.md` — acknowledgements and research assistance disclosure.
- `NOTICE` — provenance, privacy and licensing limitations.

## Evidence and limitations

Address-like constants, peripheral labels, interrupt slots and device-registry entries are not automatically verified hardware registers or silicon specifications.

No official SC6531DA register manual, complete board schematic or firmware redistribution grant was supplied. The exact CPU core, some peripheral semantics, interrupt numbering, NV record formats and immutable BootROM behavior remain open questions.

Raw dumps, decompressed firmware images, raw NV payloads, complete firmware string inventories and personal user-volume artifacts are not included.

The validation results document work performed during the research audit. This repository is a whitepaper and supporting research archive; it does not distribute firmware extraction or analysis software.

## License

The documentation and original dataset compilations are provided under the Creative Commons Attribution-ShareAlike 4.0 International license, only to the extent that the maintainer holds the necessary rights.

See [`LICENSE`](LICENSE). Firmware, third-party material, trademarks and personal data are excluded from that license.
