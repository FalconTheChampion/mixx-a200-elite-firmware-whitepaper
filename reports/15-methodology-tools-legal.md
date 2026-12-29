# 15 — Methodology, Tools, Attribution and Licensing

## 15.1 Analysis workflow

The original analysis notes describe the following workflow:

1. **Flash mapping:** classify fixed-size blocks using entropy, erased-byte ratios and printable-byte ratios.
2. **Structure discovery:** scan for marker bytes and likely headers such as `TRAPGAMI`, `DRPS`, `COLB`, `CAPN` and `A5A55A5A`.
3. **String triage:** extract printable strings from firmware images. The full string CSVs have been removed from the public release; only short technical evidence excerpts are retained.
4. **Instruction analysis:** disassemble ARM and Thumb regions with Capstone; inspect reset vectors, literal pools, call-like branches and candidate address constants.
5. **Container extraction:** reproduce the nine image/segment outputs from the raw dump with `scripts/reproduce_from_raw.py`; the standalone decoder helper is adapted from the Unlicensed `fphelper/lzmadec.h` implementation.
6. **Raw indexing:** regenerate the CAPN chunk table, raw markers, flash input hash metadata and FAT12 BPB with `scripts/analyze_raw_flash.py`.
7. **Structured interpretation:** retain separately reviewed flash-layout, chip-table, clock, display, memory-map and device/module candidate datasets; the historical scripts are not their authoritative generator.
8. **Privacy review:** remove raw NV bytes, personal artifacts, full directory listings and large string inventories from the public package.

## 15.2 Tools and software used

See [`../CREDITS.md`](../CREDITS.md) and [`../REFERENCES.md`](../REFERENCES.md) for detailed credits, URLs, license identifiers and the role of each source. Principal tools and projects:

| Tool/project | Use in this study | Upstream license/status |
|---|---|---|
| `spd_dump` / `fphelper`, in `spreadtrum_flash` | reported original dump/unpack toolchain; the new reproducer adapts the `fphelper/lzmadec.h` decoder logic | repository `LICENSE` is The Unlicense, not MIT [R1]; included decoder helper carries `scripts/vendor/UNLICENSE` |
| `bzpwork` | stone-image structure and LZMA-SPD prior art | repository identifies GPL-3.0 [R2] |
| `UniFlash` | independent documentation of stone-image extraction and LZMA-SPD terminology | project README; Unlicense in repository [R3] |
| Capstone | ARM/Thumb disassembly framework used by the Python scripts | BSD license; preserve upstream notice if redistributing Capstone itself [R6] |
| Python 3 | scripts and data processing | Python Software Foundation License Version 2 for Python itself [R7] |
| XZ Utils `lzcat` | baseline test of standard LZMA-alone streams | XZ Utils project; `lzcat` is an alias for LZMA-format decompression [R8] |
| GCC / Clang C compiler | builds the temporary standalone LZMA-SPRD helper during reproduction | compiler is an external tool; no compiler code is bundled [R17] |
| GitHub | hosting and upstream source browsing | service, not a source license |

The only third-party decoder source included is an adaptation of `fphelper/lzmadec.h`, located at `scripts/vendor/spreadtrum_lzma_sprd.c` and licensed under The Unlicense. Its full license text is in `scripts/vendor/UNLICENSE`. No `spd_dump`, full `fphelper`, `bzpwork`, UniFlash, Capstone or XZ Utils source or executable is bundled. The scripts under `scripts/legacy-exploratory/` remain historical and path-bound; the new raw reproducer and raw-indexing scripts are the supported pipeline for image extraction and the raw-derived datasets they explicitly generate.

## 15.3 AI assistance disclosure

The initial analysis and draft report were produced with assistance from **GLM 5.3 Max**, as described in the project history supplied by the maintainer. This audit and the release-documentation revisions were assisted by **ChatGPT (GPT-6)** on 30 December 2026. AI-generated interpretations are not primary evidence. All register semantics, format details, legal conclusions and security statements require human review against the binary, upstream sources and applicable law.

## 15.4 License strategy for this repository

There is no single universally best copyleft license for both software and a technical whitepaper. This project uses a two-part strategy:

- **Code in `scripts/`: GNU GPL-3.0-or-later** (`SPDX-License-Identifier: GPL-3.0-or-later`). This is a strong software copyleft license requiring covered derivative distributions to remain under GPL-compatible terms and source-access obligations to be respected. The text of GPL version 3 is in `LICENSE` [R11].
- **Original prose, diagrams and original non-software datasets in `reports/`, `data/` and project documentation: Creative Commons Attribution-ShareAlike 4.0 International** (`SPDX-License-Identifier: CC-BY-SA-4.0`). It requires attribution and share-alike for adaptations while allowing commercial reuse [R12]. The full text is in `LICENSE-CC-BY-SA-4.0.txt`.

This is the recommended copyleft pairing for this repository's mixed code/documentation contents. Do not apply either license to firmware binaries, upstream tools, extracted proprietary text, personal data or third-party materials. A license can only be granted for rights the maintainer owns or has permission to license.

## 15.5 Legal and rights limitations

This section is a repository hygiene note, not legal advice and not a declaration that publication is lawful in every jurisdiction.

- The external firmware may contain copyrighted code, documentation, graphics, audio, data, third-party components and proprietary configuration. The maintainer cannot grant rights to those materials merely by placing GPL or CC terms in this repository.
- The public package intentionally excludes raw dumps, decompressed firmware images, complete printable-string inventories, raw NV records and personal user-volume artifacts.
- Facts such as addresses, sizes, chip identifiers and structural offsets may be reported as factual observations, but extensive firmware text or code excerpts are not included.
- The Indian Copyright Act, 1957, section 52 contains specific exceptions relating to lawful possession, interoperability information, study/testing and non-commercial personal use [R13]. The scope and application of these provisions to a particular act of extraction or public redistribution is a legal question; they should not be summarized as a blanket permission to publish firmware-derived material.
- Trademark names are used only to identify the device and technology. No endorsement by MIXX, Spreadtrum, UNISOC, GigaDevice, Eclipse Foundation or upstream tool authors is implied.

Before public release, obtain legal advice if there is any doubt about whether particular firmware-derived text, data, or protocol details may be redistributed. This repository is not a substitute for permission from relevant rights holders.

## 15.6 Reproducibility status

The public repository intentionally excludes raw dumps and decoded firmware images. `scripts/reproduce_from_raw.py` accepts the 4 MiB image or a 16 MiB fourfold probe, compiles the standalone decoder in a temporary directory, regenerates all nine image/segment files, writes a private manifest, and verifies the pinned output hashes. With `--verify-against`, it also performs byte-for-byte comparisons against an existing private image directory. `scripts/analyze_raw_flash.py` regenerates the raw marker table, full CAPN chunk index, input hash metadata and FAT12 BPB in a user-selected output directory.

The pipeline was run against both supplied raw files in a Linux environment using Python 3.13.5 and GCC 14.2.0. All nine outputs matched the private extraction archive byte-for-byte in both runs. The historical scripts under `scripts/legacy-exploratory/` remain path-bound and are not the supported data-generation pipeline. The reproduced raw pipeline does not regenerate every interpretive candidate table (for example, the ADI/MMIO, IRQ, RTOS and LCD tables); those remain evidence-qualified research datasets requiring separate review.

For reproduction, a researcher needs the same raw dump (matching its SHA-256), Python 3.10+, and a C11 compiler such as GCC or Clang. Keep raw dumps and generated firmware images outside the public repository. The included decoder subset is clearly separated from the repository's GPL code license and carries its own Unlicense notice.

## 15.7 Future work

- Independently review the decoder helper and parsing scripts against the upstream source and additional SC6531-family samples.
- Rebuild a portable generator for the remaining interpretive candidate tables, with fixtures and evidence trails.
- Obtain an SC6531DA register manual and primary flash/SoC datasheets.
- Validate ADI access semantics and controller bitfields.
- Parse device/module and interrupt tables with an evidence chain from raw bytes to code references.
- Identify the precise RTOS version and license applicable to the historical firmware.
- Run an independent privacy and legal review before adding NV, filesystem or extracted-string data.
