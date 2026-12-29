<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Separately licensed LZMA-SPRD decoder helper

`spreadtrum_lzma_sprd.c` adapts the Spreadtrum-specific LZMA decoder logic from `ilyakurdyukov/spreadtrum_flash/fphelper/lzmadec.h` and adds a small project-specific wrapper for decoding CAPN chunks and a single raw LZMA-SPRD block.

- Upstream project: <https://github.com/ilyakurdyukov/spreadtrum_flash>
- Upstream source path: `fphelper/lzmadec.h`
- Upstream Git blob SHA-1: `a8fb7dcdbe8eb453978d9ef3df128d62c766a963`
- Upstream license: The Unlicense (full text in `UNLICENSE`)
- SPDX identifier on the C source: `Unlicense`

This directory's decoder adaptation is deliberately excluded from the root GPL-3.0-or-later grant. The Python wrapper and analysis scripts outside `vendor/` remain GPL-3.0-or-later. Do not remove or replace the separate license notice without reviewing the upstream source provenance.
