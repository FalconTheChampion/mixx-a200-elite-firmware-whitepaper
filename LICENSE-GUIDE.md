# License guide

## Recommended licensing split

This is a mixed-content repository, so it uses two purpose-specific copyleft licenses:

1. **Program code:** GNU GPL version 3 or (at your option) any later version (`GPL-3.0-or-later`). This is stated in each Python source file. `LICENSE` contains the GPLv3 license text.
2. **Original report text and original, non-software datasets:** Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`). `LICENSE-CC-BY-SA-4.0.txt` contains the full legal code.

This combination is more appropriate than forcing a Creative Commons license onto software or a software license onto a prose report. It preserves share-alike obligations for both categories. CC BY-SA 4.0 permits commercial reuse with attribution and share-alike; the `NC` restriction is intentionally not used because it would not be an open-content license.

## Exclusions

Neither license covers:

- MIXX, Spreadtrum/UNISOC, GigaDevice or other third-party trademarks;
- original firmware, BootROM, FDLs, RTOS, application code, graphics, fonts, ringtones or data;
- third-party utilities and code listed in `THIRD_PARTY_NOTICES.md`;
- personal data or information subject to privacy/publicity rights;
- any material for which the maintainer lacks the necessary rights.

A repository license is not a substitute for a firmware redistribution license. If a file is not the maintainer's original work or is derived from protected third-party material, determine its status separately and exclude it when in doubt.

## Contributor terms

Contributions to `scripts/` must be provided under GPL-3.0-or-later. Contributions to `reports/`, original `data/` files and documentation must be provided under CC BY-SA 4.0. A contributor must have the right to license their own contribution under those terms and must not upload firmware binaries, proprietary extracts or personal data.

## No legal opinion

This guide records the project's intended license scope; it does not decide whether any particular firmware-derived output is copyrightable, permitted by an exception, or lawful to redistribute in a particular jurisdiction. Seek qualified legal advice where needed.

## Separately licensed bundled decoder subset

The file `scripts/vendor/spreadtrum_lzma_sprd.c` is an adaptation of the LZMA-SPRD decoder logic in `ilyakurdyukov/spreadtrum_flash/fphelper/lzmadec.h`. It is separately marked `SPDX-License-Identifier: Unlicense` and accompanied by the full `scripts/vendor/UNLICENSE` text. It is excluded from the repository's GPL-3.0-or-later code grant. The wrapper and extraction scripts outside `scripts/vendor/` remain under GPL-3.0-or-later.
