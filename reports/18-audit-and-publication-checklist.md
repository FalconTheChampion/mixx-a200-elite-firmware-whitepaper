# 18 — Archive Audit and Public-Release Checklist

## Inputs audited

- `mixx-a200-elite-firmware-analysis-public.zip`
- `mixx-a200-decompressed-images-PRIVATE.zip`

The public archive contained 56 ZIP entries and 21 CSV files before this revision. The private archive contained nine decompressed binary image/segment files plus `compression_chunks.csv`.

## Successful integrity checks

- All nine private binary files were found in `extracted/manifest.txt`.
- Every one of the nine computed SHA-256 values exactly matched its manifest entry.
- The `compression_chunks.csv` file in the private archive was byte-identical to the public CSV (71,387 bytes; SHA-256 `f775706f9b8eeb888e895075de981eb30b03045947eb613036dbd19e073f52af`).
- The public archive did not include the decompressed firmware binary files.

## Problems found in the original draft

1. The `spreadtrum_flash` license was described as MIT; its upstream repository's `LICENSE` file is The Unlicense [R1].
2. Several legacy scripts contain absolute `/tmp/...` paths and cannot run from a clean clone.
3. The generated `boot_init_segments.csv` contained values that look like instruction words and did not match the table transcribed in chapter 04.
4. `nv_items.csv` included raw record bytes and many rows from erased/noisy regions; one sample contained UTF-16-looking text. This was inappropriate for a public data table.
5. Full `strings_*.csv` files contained thousands of firmware-derived strings, including debug strings and configuration material. They were removed.
6. `fat_filesystem.csv` exposed user-volume filenames and metadata; it was removed.
7. The broad RTOS object count came from string heuristics, not proof of instantiated ThreadX control blocks. The broad CSV and count were removed/recast as selected candidates.
8. `mmio_registers.csv` mixed literal-pool constants, shared-memory-like addresses and other candidates; it overstated the evidence to call all rows verified MMIO registers.
9. `adi_registers.csv` treated the entire `0x8B000000` region as an ADI/PMIC register map, although one candidate (`0x8B0001C0`) appears to be a broader system enable/clock-control field. The file is now treated as address candidates.
10. The interrupt-name table slots were presented as canonical IRQ numbers without resolving the separate boot/main table mappings.
11. The security chapter inferred an absence of secure boot and authentication from the external-flash image alone, even though immutable BootROM is not in the dump. Those conclusions were rewritten as unresolved questions.
12. The original legal section made broad claims about what is “safe to publish.” The revised legal notes avoid claiming blanket legality and cite the actual Indian statutory text without extending it beyond its wording.
13. The revised interrupt CSV initially lost its table-slot and name columns during normalization; those values are now restored from the original 48-row dataset, with slots explicitly distinguished from silicon IRQ numbers.
14. Two non-text `parent_bus` fields in the earlier device-registry parse contained replacement/control characters; the revised dataset marks them unresolved instead of publishing corrupted values.
15. The initial normalization pass accidentally left the MMIO candidate-value column empty. All 619 address values have now been restored by row-matching the original address, image, reference-count and code-offset fields; prior bank labels remain explicitly hypotheses.

## Changes made in this revised package

- Added detailed `CREDITS.md`, `REFERENCES.md`, `THIRD_PARTY_NOTICES.md` and `LICENSE-GUIDE.md`.
- Corrected the `spreadtrum_flash` license attribution.
- Reframed the license split as GPL-3.0-or-later for code and CC BY-SA 4.0 for original documentation/data.
- Removed full firmware string inventories, raw NV record bytes, user file names/metadata and broad unverified object lists.
- Replaced candidate datasets with names and confidence notes that better reflect their evidence.
- Rewrote security, ADI, interrupt and RTOS chapters to distinguish observation from inference.
- Added evidence rubric, validation plan and release checklist.
- Moved the older path-bound scripts under `scripts/legacy-exploratory/` and added a small path-independent verifier.

## Remaining blockers before calling this a release-ready public repo

- At the time of the initial archive audit, raw dumps were unavailable. A follow-up raw-image audit on 30 December 2026 has now verified the raw file hashes, exact 4x repetition, major DRPS/CAPN positions and all 1,173 chunk offsets/header fields.
- The original exploratory scripts remain historical and path-bound. The new extraction pipeline reproduces the nine binary outputs and raw-derived chunk/marker/BPB datasets; the remaining interpretive tables are not all regenerated automatically.
- No vendor SC6531DA register manual, flash datasheet, board schematic or firmware redistribution grant was supplied.
- The legal status of all firmware-derived technical metadata and short excerpts has not been professionally reviewed.
- The maintainer must confirm that they own the original analysis contributions and may license them under the selected terms.

## Checklist for the maintainer

- [x] Re-run raw-input hash and mirror checks from the original dump files (follow-up audit: passed).
- [ ] Verify that no `.bin`, `.pac`, `.img`, `.elf`, `.hex`, `.rom`, raw dump or private archive is committed.
- [x] Run `scripts/verify_release.py` against the private decompressed-image directory (manifest and package-hygiene checks passed).
- [x] Rebuild the standalone LZMA-SPRD decoder helper and regenerate all nine image/segment files from both raw inputs; all output hashes and byte-for-byte comparisons passed.
- [x] Regenerate the raw CAPN chunk index, raw marker table, input hash metadata and FAT12 BPB using `scripts/analyze_raw_flash.py`.
- [x] Run the Python unit tests and C helper syntax check in CI-compatible form (see `.github/workflows/ci.yml`).
- [ ] Review every file under `data/` and `reports/` for accidental personal data.
- [ ] Check all external references and licenses at the time of public release.
- [ ] Have rights and publication questions reviewed by a qualified legal professional.
- [ ] Have the register/boot claims independently reviewed by an embedded-systems researcher.
- [ ] Only then change the project status from “research draft” to “reviewed release”.


## Follow-up raw-image audit — 30 December 2026

The original 4 MiB and 16 MiB raw dumps were supplied after the initial archive audit. This enabled direct verification of their SHA-256 hashes and the four identical 4 MiB quarters in the 16 MiB probe. The audit also verified the two CAPN relative-offset tables (856 user offsets and 317 rSso offsets), every listed chunk header field, the corrected terminal chunk spans, and the FAT12 BPB at `0x3EC3D6`.

The follow-up exposed additional errors in the first reviewed package:
- `flash_layout.csv` mislabeled the resource range and overlapped the kernel range.
- `flash_chips_supported.csv` was decoded with the wrong record stride/field layout; the actual table is 24 records of 32 bytes beginning at `0x60`.
- `build_info.csv` called `0xC86016` a `GD25Q16CS`; independent references map it to the GD25LQ32 family.
- The third NV copy label was not supported by the raw region boundaries.
- The FAT12 BPB begins at `0x3EC3D6`, three bytes before the earlier reported offset, and its volume ends at `0x3FF7D6`.
- The last chunk sizes were zero in the old CSV; they are now calculated to the offset-table boundaries.

These corrections improve raw-layout and container confidence. The new `scripts/reproduce_from_raw.py` now reproduces all nine private image/segment outputs byte-for-byte from both the raw 4 MiB dump and the 16 MiB fourfold probe. `scripts/analyze_raw_flash.py` regenerates the raw-verified chunk, marker, hash and FAT12 BPB datasets. The legacy exploratory scripts remain non-portable, and this work does not establish a legal right to redistribute firmware-derived material.
