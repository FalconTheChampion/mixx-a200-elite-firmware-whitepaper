# MIXX A200 Elite — Firmware Reverse-Engineering Whitepaper

A static-analysis research dossier for firmware attributed to the MIXX A200 Elite keypad phone and the Spreadtrum SC6531DA family.

> **Research draft.** This is not a source-code decompilation, a vendor datasheet, a security certification, a legal clearance opinion, or yet a fully reproducible build. The raw 4 MiB/16 MiB dump files were not included in the archives audited for this release.

## At a glance

- **9 decompressed image/segment files** are recorded in the private-image manifest. All nine hashes match the public manifest.
- The prior analysis reports a Spreadtrum **stone-image** structure and **1,173** chunk rows: 856 user-image chunks and 317 resource chunks.
- The compression and container findings are cross-referenced against independent projects including `spreadtrum_flash`, `bzpwork` and `UniFlash`.
- Address, device-tree and interrupt-table datasets are explicitly marked as **candidates**, not silicon-certified register maps.
- Raw NV payloads, full string inventories and user filesystem metadata from the original draft have been removed from this public package.

## Read the whitepaper

| Chapter | Subject |
|---:|---|
| 01 | Executive summary, scope and decompressed image inventory |
| 02 | Device identity, SoC-family evidence and platform caveats |
| 03 | Flash layout and stone-image hierarchy |
| 04 | Boot-chain observations and provisional init segments |
| 05 | LZMA-SPD, container chunks and decompression references |
| 06 | Memory-map observations and address-space caveats |
| 07 | MMIO/address-reference candidates |
| 08 | Analog-die and system-register-window candidates |
| 09 | Interrupt-name and device-registry tables |
| 10 | Peripheral observations |
| 11 | RTOS / ThreadX indicators |
| 12 | BSL protocol observations and related projects |
| 13 | NV regions and FAT-like user volume (privacy-minimized) |
| 14 | Security observations and unresolved questions |
| 15 | Methodology, tools, credits, licenses and legal limitations |
| 16 | Evidence model and confidence rubric |
| 17 | Open questions and validation roadmap |
| 18 | Audit results, dataset integrity and publication checklist |

## Repository layout

```text
.
├── README.md
├── NOTICE
├── LICENSE                         # GPL-3.0-or-later scope for code
├── LICENSE-CC-BY-SA-4.0.txt        # CC BY-SA 4.0 scope for prose/data
├── LICENSE-GUIDE.md
├── CREDITS.md
├── THIRD_PARTY_NOTICES.md
├── REFERENCES.md
├── reports/                        # 18 whitepaper chapters
├── data/                           # minimized CSV evidence tables (18 files)
├── extracted/manifest.txt          # SHA-256 of private image outputs
├── scripts/verify_release.py       # release/manifest verifier
├── scripts/legacy-exploratory/     # historical, path-bound scripts
└── audit/validation-report.md      # audit performed on supplied archives
```

## Licensing

This is a mixed code/documentation project, so it uses two purpose-specific copyleft licenses:

- `scripts/`: **GNU GPL-3.0-or-later**.
- `reports/`, original project documentation and original non-software datasets: **CC BY-SA 4.0**.

These grants cover only material the maintainer has the right to license. They do not cover firmware, upstream tools, third-party components, extracted proprietary content or personal data. Read [`LICENSE-GUIDE.md`](LICENSE-GUIDE.md) and [`NOTICE`](NOTICE) before publication.

## Credits and references

All tools, upstream projects, documentation sites, legal sources and AI assistance are listed in [`CREDITS.md`](CREDITS.md), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`REFERENCES.md`](REFERENCES.md). One important correction: `spreadtrum_flash` declares **The Unlicense**, not MIT [R1].

## Verification

Use Python 3.10 or newer for the package verifier:

```bash
python scripts/verify_release.py --repo . --images-dir /path/to/private/decompressed-images
```

This verifies the nine SHA-256 values in `extracted/manifest.txt` and checks public-package hygiene. It does **not** recreate decompression, reparse the raw flash, or prove the accuracy of every CSV. The historical scripts in `scripts/legacy-exploratory/` contain machine-specific paths and are not advertised as a working end-to-end pipeline.

See [`reports/18-audit-and-publication-checklist.md`](reports/18-audit-and-publication-checklist.md) for the detailed result of the archive audit.
