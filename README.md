# MIXX A200 Elite — Firmware Reverse-Engineering Whitepaper

A static-analysis research dossier for firmware attributed to the MIXX A200 Elite keypad phone and the Spreadtrum SC6531DA family.

> **Research draft.** This is not a source-code decompilation, a vendor datasheet, a security certification, or a legal clearance opinion. Raw-to-image reproduction is now scripted and validated, but several interpretive hardware tables and rights questions remain open. Raw dumps and decompressed firmware binaries remain excluded from this public repository.

## At a glance

- **9 decompressed image/segment files** are recorded in the private-image manifest. All nine hashes match the public manifest.
- The raw follow-up audit confirms the Spreadtrum **stone-image** markers, 856 user chunks and 317 resource chunks. All 1,173 offsets and header fields match the raw 4 MiB image, and all 1,173 chunks now decode successfully.
- The compression and container findings are cross-referenced against independent projects including `spreadtrum_flash`, `bzpwork` and `UniFlash`.
- The 16 MiB probe is exactly four byte-identical copies of the 4 MiB dump. The raw-to-image pipeline has been run on both inputs and all nine outputs match the private image archive byte-for-byte.
- The NOR descriptor records JEDEC bytes `C8-60-16` and a 4 MiB configured size; public references map this ID to the GD25LQ32 family. Exact part suffix/package remains unconfirmed.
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
├── data/                           # minimized CSV evidence tables and raw audit JSON
├── extracted/manifest.txt          # SHA-256 of private image outputs
├── scripts/reproduce_from_raw.py  # raw-to-nine-image reproducer (private outputs)
├── scripts/analyze_raw_flash.py   # regenerates raw-derived evidence datasets
├── scripts/verify_release.py      # release/manifest verifier
├── scripts/vendor/                # separately Unlicensed LZMA-SPRD helper
├── scripts/tests/                 # small decoder unit tests
├── scripts/legacy-exploratory/    # historical, path-bound scripts
└── audit/validation-report.md      # audit performed on supplied archives
```

## Licensing

This is a mixed code/documentation project, so it uses two purpose-specific copyleft licenses:

- `scripts/`: **GNU GPL-3.0-or-later**.
- `reports/`, original project documentation and original non-software datasets: **CC BY-SA 4.0**.

These grants cover only material the maintainer has the right to license. They do not cover firmware, upstream tools, third-party components, extracted proprietary content or personal data. Read [`LICENSE-GUIDE.md`](LICENSE-GUIDE.md) and [`NOTICE`](NOTICE) before publication.

## Credits and references

All tools, upstream projects, documentation sites, legal sources and AI assistance are listed in [`CREDITS.md`](CREDITS.md), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`REFERENCES.md`](REFERENCES.md). The included decoder subset is adapted from `fphelper/lzmadec.h` and remains under its upstream **Unlicense**, not the root GPL [R1, R18].

## Reproduce from a raw dump

Requirements: Python 3.10+ and a C11 compiler (GCC or Clang). Keep the raw dump and all generated firmware images **outside this repository**.

```bash
python scripts/reproduce_from_raw.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-private-images \
  --verify-against /path/to/previous-private-decompressed-images

python scripts/analyze_raw_flash.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-raw-audit

python scripts/verify_release.py --repo . \
  --images-dir /path/outside/repository/mixx-private-images
```

`reproduce_from_raw.py` accepts the raw 4 MiB dump or a 16 MiB probe only after confirming four identical 4 MiB quarters. It rebuilds a temporary decoder helper, extracts the `ps`, kernel, user and resource images, decodes the boot-init LZDEC3 segment, extracts the keymap, writes a private manifest and checks all nine expected SHA-256 values. `--verify-against` additionally compares all nine outputs byte-for-byte with an existing private extraction.

`analyze_raw_flash.py` regenerates the 1,173-row CAPN chunk index, raw marker table, input hash metadata and privacy-minimized FAT12 BPB details. It does not regenerate every interpretive candidate table (for example, ADI/MMIO, IRQ, RTOS and LCD candidates); those require separate evidence review. The historical scripts in `scripts/legacy-exploratory/` remain path-bound and are not the supported pipeline.

The decoder subset in `scripts/vendor/` is adapted from `fphelper/lzmadec.h` in `spreadtrum_flash` and remains under its upstream Unlicense, with a separate license copy. It is not covered by the repository's GPL license. See `CREDITS.md`, `THIRD_PARTY_NOTICES.md` and `REFERENCES.md`.

## Local checks

```bash
python -m compileall -q scripts
python -m unittest discover -s scripts/tests -v
cc -std=c11 -Wall -Wextra -fsyntax-only scripts/vendor/spreadtrum_lzma_sprd.c
```

See [`audit/reproduction-report.md`](audit/reproduction-report.md) and [`reports/18-audit-and-publication-checklist.md`](reports/18-audit-and-publication-checklist.md) for the measured reproduction results and remaining research limitations.
