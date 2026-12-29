# References and research bibliography

**Access date for web references:** 30 December 2026. URLs are provided so readers can inspect the primary repositories and legal texts. A link is not an endorsement and does not mean that code was copied into this project.

## Spreadtrum / UNISOC reverse-engineering ecosystem

**[R1] ilyakurdyukov, `spreadtrum_flash` — repository README and source tree.**  
<https://github.com/ilyakurdyukov/spreadtrum_flash>  
Used as the reported device-dump toolchain reference (`spd_dump`) and as the source of `fphelper`/Spreadtrum-specific extraction behavior. Its README explicitly lists SC6530/SC6531DA feature phones as supported for flash dumping. The repository's `LICENSE` file is **The Unlicense**, not MIT: <https://github.com/ilyakurdyukov/spreadtrum_flash/blob/main/LICENSE>. The tool is not bundled here.

**[R2] ilyazx, `bzpwork` — Spreadtrum SC6530/SC6531 stone-image packer/unpacker.**  
<https://github.com/ilyazx/bzpwork>  
Format prior art for stone-image blocks and LZMA-SPD packing. GitHub identifies the project as GPL-3.0; the project page links its `LICENSE.txt` and `Readme.txt`. This repository does not include `bzpwork` source.

**[R3] Luxferre, `UniFlash` — Unisoc/Spreadtrum feature-phone flasher and stone-image unpacker.**  
<https://code.luxferre.top/luxferre/uniflash>  
Independent cross-reference for the `ps.bin`, `kern.bin`, `user.bin`, `rsrc.bin` output naming and LZMA-SPD / LZMA-B3 terminology. Its README describes the project as an unpacker/flasher and names `stoned.py` for stone-image handling. Not bundled here.

**[R4] kagaimiq, `sprdproto`.**  
<https://github.com/kagaimiq/sprdproto>  
A separate implementation that speaks a Spreadtrum/UNISOC download-mode protocol. Used only as contextual prior art for BSL terminology and protocol diversity; its README notes its primary proof-of-concept target is SC7731G, not this handset. MIT license shown by GitHub.

**[R5] fxsheep, `sharkalaka`.**  
<https://github.com/fxsheep/sharkalaka>  
A Spreadtrum/UNISOC download-mode communication tool listed in the author's public repositories. Included as a related tool reference, not as an implementation dependency. Check the repository's current archive state and license before reuse.

**[R14] ilyakurdyukov, `fpdoom` — feature-phone platform research.**  
<https://github.com/ilyakurdyukov/fpdoom>  
Consulted as related SC6530/SC6531 platform context during early exploration. It is not the unpacker used for this firmware study, and no code is included. GitHub identifies the repository as The Unlicense.

## Disassembly and general-purpose tools

**[R6] Capstone Disassembly Framework.**  
<https://github.com/capstone-engine/capstone> · <https://www.capstone-engine.org/>  
Used by the Python analysis scripts to decode ARM/Thumb instructions. The upstream project describes its license as BSD; the upstream license text is at <https://github.com/capstone-engine/capstone/blob/next/LICENSES/LICENSE.TXT>. If redistributing Capstone binaries or source, include its complete notice. This repository only declares it as an external dependency; it does not bundle Capstone.

**[R7] Python documentation — History and License.**  
<https://docs.python.org/3/license.html>  
Python software and documentation are licensed under the Python Software Foundation License Version 2. This is a runtime/tool attribution, not an additional license on this repository's scripts.

**[R8] XZ Utils manual / `lzcat` behavior.**  
<https://www.tukaani.org/xz/man/xz.1.html>  
Documents `lzcat` as the legacy LZMA-format decompression alias. It was used as a baseline test of standard LZMA-alone compatibility. XZ Utils is not a decoder for the Spreadtrum-specific modification.

## Architecture / RTOS context

**[R9] Arm, ARMv5 Architecture Reference Manual.**  
<https://support.arm.com/documentation/ddi0100/latest>  
General architectural reference for interpreting ARMv5-family instructions and processor modes. It does not establish the exact core revision inside this handset.

**[R10] Eclipse ThreadX project and FAQ.**  
<https://github.com/eclipse-threadx> · <https://threadx.io/faq/>  
Current stewardship/context reference for the ThreadX ecosystem. It is not evidence of the exact historical RTOS version or license in this 2013-era firmware.

## License and legal references

**[R11] GNU General Public License, version 3.**  
<https://www.gnu.org/licenses/gpl-3.0.html> · SPDX: <https://spdx.org/licenses/GPL-3.0.html>  
License text used for this repository's code-license scope (with each covered script designated GPL-3.0-or-later).

**[R12] Creative Commons Attribution-ShareAlike 4.0 International.**  
Deed: <https://creativecommons.org/licenses/by-sa/4.0/deed.en> · Legal code: <https://creativecommons.org/licenses/by-sa/4.0/legalcode>  
License used for original documentation and original, licensable datasets.

**[R13] Government of India, Copyright Act, 1957, Section 52.**  
<https://ipindia.gov.in/acts/copyright-act-1957/section-52-2>  
Statutory source for certain exceptions, including specified acts involving lawful possession, interoperability information, study/testing and personal non-commercial use of computer programs. The project's use of this source is descriptive only; applicability to a particular act of extraction or public redistribution requires legal analysis.

## Research limitations

No official SC6531DA register manual, SoC datasheet, board schematic, flash datasheet, source code package or firmware redistribution license was supplied for this report. The exact product flash suffix, register bitfields, hardware IRQ numbering, immutable BootROM checks and historical ThreadX license therefore remain open questions.

## Flash-device identification cross-check

**[R15] GigaDevice, GD25LQ32D product page and datasheet listing.**
<https://www.gigadevice.com/product/flash/spi-nor-flash/gd25lq32d>
Manufacturer product page identifies GD25LQ32D as a 32-Mbit SPI NOR device and lists its voltage range. The firmware's `C8-60-16` ID is not by itself sufficient to establish the exact suffix or package fitted to the handset.

**[R16] U-Boot, SPI NOR flash device-ID table (`spi_flash_ids.c`).**
<https://github.com/u-boot/u-boot/blob/master/drivers/mtd/spi/spi_flash_ids.c>
The GigaDevice section includes the JEDEC identifier `0xc86016` under the `gd25lq32` family. This is an independent software-table cross-reference, not a physical chip-marking inspection.

**[R17] GNU Compiler Collection (GCC).**
<https://gcc.gnu.org/> · <https://gcc.gnu.org/onlinedocs/>
C11 compiler used to build the temporary standalone decoder helper during validation (GCC 14.2.0). The compiler is an external build tool and is not bundled.

**[R18] `spreadtrum_flash/fphelper/lzmadec.h` — LZMA-SPRD decoder source file.**
<https://github.com/ilyakurdyukov/spreadtrum_flash/blob/main/fphelper/lzmadec.h>
File-level upstream source for the decoder adaptation under `scripts/vendor/spreadtrum_lzma_sprd.c`. The fetched upstream Git blob SHA-1 was `a8fb7dcdbe8eb453978d9ef3df128d62c766a963`. The upstream repository's `LICENSE` declares The Unlicense; the exact license text is included at `scripts/vendor/UNLICENSE`.
