# 15 — Methodology, Tools, Attribution and Legal Limitations

## 15.1 Research methodology

The whitepaper was prepared using static analysis and cross-referencing of firmware structures.

The principal stages were:

1. **Flash mapping:** classify regions using offsets, entropy, erased-byte ratios and printable-byte ratios.
2. **Structure discovery:** identify markers and likely headers, including TRAPGAMI, DRPS, COLB, CAPN and A5A55A5A.
3. **String analysis:** examine selected printable strings for platform, RTOS and peripheral clues. Complete string inventories are intentionally excluded.
4. **Instruction analysis:** inspect ARM/Thumb code, reset vectors, literal pools, branches and address references.
5. **Container analysis:** examine Spreadtrum stone-image structures, LZMA-SPRD chunks and the boot-init LZDEC3 stream.
6. **Raw-image validation:** compare recorded offsets, headers, lengths, hashes and extracted outputs against the supplied raw-image evidence.
7. **Structured interpretation:** classify flash, memory, clock, display, interrupt, device and peripheral observations according to their confidence.
8. **Privacy review:** exclude raw NV bytes, personal artifacts, user directory listings and extensive firmware string inventories.

## 15.2 External tools and research projects

The following projects and tools provided research context or were used during the original analysis and validation.

| Project/tool | Role in the research |
|---|---|
| `spreadtrum_flash` | Spreadtrum flash-dump and firmware-format reference [R1] |
| `bzpwork` | Stone-image structure and LZMA-SPD prior art [R2] |
| `UniFlash` | Independent Spreadtrum/UNISOC extraction-format reference [R3] |
| `sprdproto` | Download-protocol terminology and context [R4] |
| `sharkalaka` | Related download-mode research [R5] |
| Capstone | ARM/Thumb disassembly framework [R6] |
| Python | Analysis and data-processing environment [R7] |
| XZ Utils | Baseline comparison with standard LZMA behavior [R8] |
| ARM Architecture Reference Manual | General instruction-set reference [R9] |
| Eclipse ThreadX | Current RTOS ecosystem background [R10] |
| GCC | C compiler used in the temporary validation environment [R17] |

The LZMA-SPRD decoder behavior was studied with reference to the upstream `fphelper/lzmadec.h` source [R18]. A temporary validation helper was used during the audit, but its source code and third-party decoder implementation are not distributed in this whitepaper repository.

See [`../CREDITS.md`](../CREDITS.md) and [`../REFERENCES.md`](../REFERENCES.md) for attribution and source details.

## 15.3 AI assistance disclosure

The first-pass analysis and original draft whitepaper were produced with assistance from GLM 5.3 Max, according to the project history supplied by the maintainer.

The later archive audit, corrections, privacy minimization and documentation revisions were assisted by ChatGPT (GPT-6) on 30 December 2026.

AI-generated interpretations are not primary evidence. Technical claims require independent verification against raw observations, reliable upstream sources, primary hardware documentation and applicable law.

## 15.4 Documentation license

This is a documentation-focused research repository.

The intended license for original report text and original dataset compilations is Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) [R12]. The license text is provided in the root [`LICENSE`](../LICENSE).

This license applies only to material the maintainer has the necessary rights to license. It does not grant rights to firmware, third-party code, extracted proprietary content, trademarks or personal data.

## 15.5 Legal and rights limitations

This chapter records research limitations; it is not legal advice or a declaration that every act of extraction or publication is lawful.

- The external firmware may contain copyrighted code, documentation, graphics, audio, data, third-party components and proprietary configuration.
- The public repository intentionally excludes raw dumps, decompressed firmware images, complete printable-string inventories, raw NV records and personal user-volume artifacts.
- Addresses, sizes, chip identifiers and structural offsets are reported as observations. Extensive firmware text and code excerpts are not reproduced.
- Section 52 of the Indian Copyright Act, 1957, contains specific exceptions relating to computer programs and certain acts involving lawful possession, interoperability information, study/testing and non-commercial personal use [R13]. Their application to a particular act of extraction or public redistribution requires legal analysis.
- Trademark names are used to identify the device and technology. No endorsement by MIXX, Spreadtrum, UNISOC, GigaDevice or other rights holders is implied.

Obtain qualified legal advice where there is uncertainty about whether particular firmware-derived material may be redistributed.

## 15.6 Validation record and limitations

The raw 4 MiB image and the 16 MiB repeated probe were examined during the follow-up audit. Their hashes, mirror relationship, major container offsets and all 1,173 recorded chunk headers were checked.

Nine extracted image/segment outputs were compared byte-for-byte with the supplied private reference archive. All nine comparisons passed. The corresponding hashes are recorded in `../extracted/manifest.txt`.

The detailed validation record is in [`../audit/validation-report.md`](../audit/validation-report.md).

These results apply to the supplied sample. They do not establish every register's silicon semantics, the exact flash package, the historical RTOS license, or legal clearance for all firmware-derived metadata.

## 15.7 Further research

- Obtain an SC6531DA technical reference manual and primary flash/SoC datasheets.
- Independently validate ADI access semantics and controller bitfields.
- Trace device/module and interrupt tables from raw records to actual code references.
- Identify the precise RTOS version and vendor patch set.
- Resolve NV record formats and copy relationships without exposing private data.
- Obtain independent privacy, technical and legal review before any broader publication.
